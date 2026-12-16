"""Exercise the Android NX input and pack identity checks with a file-picker stand-in."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


JAVA = Path(__file__).resolve().parents[3] / 'android/app/src/main/java/dev/nxnative/android'


class ConversionProgress(unittest.TestCase):
    @unittest.skipUnless(shutil.which('cc'), 'no C compiler')
    def test_frontend_progress_is_per_run_and_waits_for_verification(self):
        src = (Path(__file__).resolve().parents[3] / 'android/host/nxconvert_jni.c').read_text()
        self.assertIn('"--frontend"', src)
        counter = src[src.index('typedef struct {'):src.index('JNIEXPORT')]
        with tempfile.TemporaryDirectory() as tmp:
            test = Path(tmp) / 'progress.c'
            test.write_text(r'''
#include <assert.h>
#include <inttypes.h>
#include <stdatomic.h>
#include <stdio.h>
typedef struct nxformat_cancel nxformat_cancel;
''' + counter + r'''
int main(void) {
    Conversion a = {0}, b = {0};
    assert(!progress_line(&a, "PASS nx_bytes=500"));
    assert(progress_line(&a, "@PROGRESS\t0") && a.percent == 0);
    assert(progress_line(&a, "@TOTAL\t4294967296"));
    assert(progress_line(&a, "@TOTAL\t4294967296"));
    assert(progress_line(&a, "@PROGRESS\t2147483648") && a.percent == 25);
    assert(progress_line(&a, "@PROGRESS\t4294967296") && a.percent == 50);
    assert(progress_line(&a, "@TOTAL\t8589934592"));
    assert(progress_line(&a, "@PROGRESS\t4294967296") && a.percent == 50);
    assert(progress_line(&a, "@PROGRESS\t17179869184") && a.percent == 99);
    assert(progress_line(&a, "@PROGRESS\t17179869185") && a.percent == 99);
    assert(progress_line(&b, "@TOTAL\t100"));
    assert(progress_line(&b, "@PROGRESS\t3") && b.percent == 3);
}
''')
            subprocess.run(['cc', '-std=c11', '-Wall', '-Werror', 'progress.c', '-o', 'progress'],
                           cwd=tmp, check=True)
            subprocess.run(['./progress'], cwd=tmp, check=True)


@unittest.skipUnless(shutil.which('javac') and shutil.which('java'), 'no JDK')
class Playback(unittest.TestCase):
    def test_advice_invalidates_on_source_update_and_pack_change(self):
        text = (JAVA / 'NxPlayback.java').read_text()
        stamp = text[text.index('    private static String adviceStamp('):]
        stamp = stamp[:stamp.index('\n    }') + 6]
        with tempfile.TemporaryDirectory() as tmp:
            test = Path(tmp) / 'Test.java'
            test.write_text('''
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.*;
class Test {
    static class Nup {
        static boolean picker;
        static boolean picked(File f) {return picker;}
        static String extOf(String name) {return name.endsWith(".nup") ? ".nup" : null;}
        static Source source(File f) throws IOException {return new Source(f);}
        static class Source extends RandomAccessFile {
            String key = "same size and timestamp";
            Source(File f) throws IOException {super(f, "r");}
            void read(long at, byte[] buffer, int start, int count) throws IOException {
                if (at != 0 || count != 128) throw new AssertionError("read past header");
                readFully(buffer, start, count);
            }
        }
    }
    static class Pack {
        String titleId = "game", version = "1", romfsRel = "romfs", builds = "a", sourceBuilds = "b";
    }
''' + stamp + '''
    public static void main(String[] args) throws Exception {
        File game = new File("game.nup").getAbsoluteFile();
        Pack pack = new Pack();
        byte[] head = new byte[128];
        Files.write(game.toPath(), head);
        String first = adviceStamp(game, pack);
        Files.write(new File("unrelated.txt").toPath(), head);
        if (!first.equals(adviceStamp(game, pack))) throw new AssertionError("unchanged");
        head[24] = 1;
        Files.write(game.toPath(), head);
        String changed = adviceStamp(game, pack);
        if (first.equals(changed)) throw new AssertionError("index hash");
        pack.version = "2";
        String update = adviceStamp(game, pack);
        if (update.equals(changed)) throw new AssertionError("pack version");
        Files.write(new File("update.nup").toPath(), head);
        if (update.equals(adviceStamp(game, pack))) throw new AssertionError("adjacent update");
        Nup.picker = true;
        if (!update.equals(adviceStamp(game, pack))) throw new AssertionError("picker");
    }
}
''')
            subprocess.run(['javac', 'Test.java'], cwd=tmp, check=True)
            subprocess.run(['java', 'Test'], cwd=tmp, check=True)

    def test_source_switch_survives_return_to_original(self):
        launcher = (JAVA / 'MainActivity.java').read_text()
        card = launcher.split('void nxPlaybackCard(')[1].split('private void pickNx(')[0]
        self.assertIn('boolean saved = source != NxPlayback.Source.ORIGINAL', card)
        self.assertIn('boolean nx = source == NxPlayback.Source.NX', card)
        self.assertIn('new Ui.Segmented(', card)
        self.assertIn('NxPlayback.enable(this, g, index == 1)', card)
        self.assertNotIn('NxPlayback.forget', card)
        self.assertIn('R.string.nx_manage', card)
        self.assertIn('R.string.nx_convert_action', card.split('} else {')[1])
        self.assertNotIn('nx_convert_action', card.split('} else {')[0])
        manage = launcher.split('private void manageNx(')[1].split('private void confirmNxConversion(')[0]
        self.assertNotIn('nx_convert_action', manage)
        self.assertNotIn('confirmNxConversion', manage)
        settings = (JAVA / 'GameSettings.java').read_text()
        self.assertIn('playLabel(playNx)', settings)
        self.assertIn('playNx ? R.string.nx_play_archive : R.string.nx_play_original', settings)
        self.assertNotIn('Nup.isNup', card)
        self.assertLess(settings.index('a.nxPlaybackCard('), settings.index('long played = Prefs.playedMs('))

    def test_source_only_loader_and_picker(self):
        source = (JAVA / 'NxPlayback.java').read_text()
        methods = source[source.index('    private static boolean supports('):source.index('    private static Map<String, byte[]> markers(')]
        pack = (JAVA / 'Pack.java').read_text()
        key = pack[pack.index('    String generatedKey()'):]
        key = key[:key.index('\n    }') + 6]
        with tempfile.TemporaryDirectory() as tmp:
            test = Path(tmp) / 'Test.java'
            test.write_text('''
import java.io.*;
import java.util.*;
class Test {
    static class Context {}
    static class Game { String titleId = "g", gameDir = "placeholder.nup", packDir = "pack"; }
    static class Tx { static String s(int key) {return "invalid";} }
    static class R { static class string { static int nx_single_program, nx_build_ids; } }
    static class Profile {
        boolean generated = true;
        static Profile of(String id) { return new Profile(); }
        static String buildKey(long n, Map<String,String> m) {return "key";}
    }
    static class Nup {
        static final String EXT = ".nup";
        static boolean paired;
        static Nup open(File file) { return new Nup(); }
        Object find(String selector) { return paired && selector.equals("program/1") ? this : null; }
    }
    static class ParcelFileDescriptor {
        static int MODE_READ_ONLY;
        static ParcelFileDescriptor open(File f,int mode) {throw new AssertionError("opened the placeholder");}
    }
    static class PickedNup {
        static boolean is(Context c,File f) {return true;}
        static ParcelFileDescriptor descriptor(Context c,File f) {return new ParcelFileDescriptor();}
    }
    static class BuildCheck {
        static Map<String,String> builds(Pack p) {return Map.of("main","a","sdk","b");}
    }
    static class Pack {
        int program;
        String version = "0", titleId = "g", romfsProgram = "";
        String[] modules = {"main","sdk"};
        Map<String,String> sourceBuilds = new HashMap<>(Map.of("main","a","sdk","b","rtld","c"));
        static Pack read(File f) throws IOException {return new Pack();}
''' + key + '\n    }\n' + methods + '''
    public static void main(String[] args) throws Exception {
        Context c = new Context();
        Game g = new Game();
        if (!canConvert(c, g) || conversionInput(c,g)==null) throw new AssertionError();
        Nup.paired = true;
        if (canConvert(c, g)) throw new AssertionError("a program 0 pack cannot replace a paired NUP");
        Nup.paired = false;
        g.gameDir = "other.nsp";
        if (canConvert(c, g)) throw new AssertionError("NSP is not a converter input");
        g.gameDir = "placeholder.nup";
        g.titleId = "different";
        if (canConvert(c,g)) throw new AssertionError();
        Pack p = new Pack();
        if (!Arrays.equals(buildRows(p), new String[]{"main=a","rtld=c","sdk=b"})) throw new AssertionError();
        p.sourceBuilds.put("main", "different");
        try {buildRows(p); throw new AssertionError();} catch (IOException expected) {}
        p.sourceBuilds.remove("main");
        try {buildRows(p); throw new AssertionError();} catch (IOException expected) {}
        p = new Pack();
        p.program = 1;
        try {buildRows(p); throw new AssertionError();} catch (IOException expected) {}
    }
}
''')
            subprocess.run(['javac', 'Test.java'], cwd=tmp, check=True)
            subprocess.run(['java', 'Test'], cwd=tmp, check=True)


class Replacement(unittest.TestCase):
    @unittest.skipUnless(shutil.which('javac') and shutil.which('java'), 'no JVM')
    def test_only_delete_after_publication(self):
        """Exercise the actual two-way file handoff with a stand-in for Android settings."""
        source = (JAVA / 'NxPlayback.java').read_text()

        def methods(start, end):
            return source[source.index(start):source.index(end, source.index(start))]

        text = r'''
import java.io.*;
import java.nio.file.*;
import java.util.*;
class NxPlayback {
    record Context(File root) {}
    static class AppStorage { static File root(Context c) { return c.root(); } }
    static class CopyPlan { static File games(File root) { return new File(root, "games"); } }
    static class Game { String titleId = "id", gameDir; }
    static class R { static class string { static int nx_only_unavailable; } }
    static class Tx { static String s(int id) { return "unavailable"; } }
    static class JSONException extends RuntimeException {}
    static class JSONObject {
        Map<String,Object> fields = new HashMap<>();
        JSONObject put(String key, Object v) { fields.put(key,v); return this; }
        void remove(String k) { fields.remove(k); }
        String optString(String k) { return String.valueOf(fields.getOrDefault(k,"")); }
        boolean optBoolean(String k) { return Boolean.TRUE.equals(fields.get(k)); }
        long optLong(String k) { return (long)fields.get(k); }
        boolean has(String k) { return fields.containsKey(k); }
    }
    static class SaveStore { static String sha256(File f) throws IOException { return Files.readString(f.toPath()); } }
    static class Nup {
        static String EXT = ".nup";
        static Nup open(File f) throws IOException { if (!f.isFile()) throw new IOException(); return new Nup(); }
        Object base() { return this; }
    }
    static JSONObject data;
    static boolean failedWrite, busy;
    static JSONObject stored(Context c, String id, File f) {
        if (data == null) return null;
        JSONObject copy = new JSONObject();
        copy.fields.putAll(data.fields);
        return copy;
    }
    static void write(Context c, String id, File f, JSONObject value) throws IOException {
        if (failedWrite) throw new IOException();
        data = value;
    }
    static class Settings { void delete() { data = null; } }
    static Settings settings(Context c, String id, File f) { return new Settings(); }
    static JSONObject checkConverted(Game g, File f) {
        return new JSONObject().put("enabled", true).put("identity", "snapshot");
    }
    enum Source { ORIGINAL, NX, SAVED_NX }
    static Source source(Context c, Game g) { return data == null ? Source.ORIGINAL :
        data.optBoolean("enabled") ? Source.NX : Source.SAVED_NX; }
    static String standaloneRules(Context c, Game g, JSONObject j) { return "verified"; }
    static void idle(Context c, Game g) throws IOException { if (busy) throw unavailable(); }
    static File local(Context c, String name) { return new File(c.root(),name); }
    static void discardLocal(Context c, JSONObject j) throws IOException {
        File nx = local(c, j.optString("local"));
        Files.deleteIfExists(nx.toPath());
        Files.deleteIfExists(index(nx).toPath());
    }
''' + methods('    private static JSONObject read(', '    private static JSONObject stored(') + methods(
            '    private static boolean only(', '    static boolean only(') + methods(
            '    static File index(', '    private static void idle(') + methods(
            '    static boolean ownCopy(', '    private static boolean matches(') + r'''
    interface Action { void run() throws IOException; }
    static void refuse(Action action) throws IOException {
        try { action.run(); throw new AssertionError("accepted unsafe operation"); }
        catch (IOException expected) {}
    }
    public static void main(String[] args) throws IOException {
        File root = new File(args[0]);
        Context c = new Context(root);
        Game g = new Game();
        CopyPlan.games(root).mkdir();
        File nup = new File(CopyPlan.games(root), "title.nup");
        g.gameDir = nup.getPath();
        Files.writeString(nup.toPath(), "original");
        File scratch = new File(root,"work");
        scratch.mkdir();
        File nx = new File(scratch,"game.nx");
        File rebuilt = new File(scratch,"game.nup");
        File outside = new File(root,"outside.nup");
        Files.writeString(outside.toPath(), "original");
        assert !ownCopy(root, outside);
        Path link = Files.createSymbolicLink(new File(nup.getParentFile(),"link.nup").toPath(), outside.toPath());
        assert !ownCopy(root, link.toFile());
        Action replace = () -> publish(c,g,Conversion.REPLACE,scratch,"original","");
        Files.writeString(nx.toPath(),"archive");
        refuse(replace); // no restore index
        Files.writeString(index(nx).toPath(),"manifest");
        refuse(() -> publish(c,g,Conversion.REPLACE,scratch,"other",""));
        busy = true;
        refuse(replace);
        busy = false;
        failedWrite = true;
        refuse(replace);
        assert nup.isFile() && data == null;
        assert root.listFiles(f -> f.getName().endsWith(".nx")).length == 0;
        failedWrite = false;
        Files.writeString(nx.toPath(),"archive");
        Files.writeString(index(nx).toPath(),"manifest");
        replace.run();
        File kept = currentArchive(c,g,Conversion.RESTORE);
        assert !nup.exists() && kept.isFile() && index(kept).isFile();
        Action restore = () -> publish(c,g,Conversion.RESTORE,scratch,null,kept.getName());
        refuse(restore); // cancelled or incomplete output
        Files.writeString(rebuilt.toPath(),"restored");
        Files.writeString(index(kept).toPath(),"corrupt");
        refuse(restore);
        Files.writeString(index(kept).toPath(),"manifest");
        Files.writeString(nup.toPath(),"new");
        refuse(restore);
        assert Files.readString(nup.toPath()).equals("new") && kept.isFile();
        assert only(read(c,g.titleId,nup)); // never enable Forget for a different NUP
        Files.delete(nup.toPath());
        assert restoreBytes(c,g) == "original".length();
        failedWrite = true;
        refuse(restore);
        assert !nup.exists() && rebuilt.isFile() && kept.isFile();
        assert data.optString("nupSha256").equals("original");
        failedWrite = false;
        restore.run();
        assert Files.readString(nup.toPath()).equals("restored");
        assert !kept.exists() && !index(kept).exists() && data == null;
        assert Files.readString(outside.toPath()).equals("original");

        // An older installation with both formats must reuse the archive.
        data = new JSONObject().put("local", kept.getName()).put("enabled", true);
        assert read(c,g.titleId,nup) == null; // unavailable archive after an interrupted rename
        Files.writeString(kept.toPath(),"archive");
        Files.writeString(index(nx).toPath(),"manifest");
        long saved = publish(c,g,Conversion.KEEP,scratch,"restored",kept.getName());
        assert saved == "restored".length() - index(kept).length();
        assert !nup.exists() && kept.isFile() && !nx.exists();
        // Process killed between publishing the verified NUP and deleting NX.
        data.put("nupSha256","verified");
        Files.writeString(nup.toPath(),"unrelated");
        refuse(restore);
        assert kept.isFile() && only(data);
        Files.writeString(nup.toPath(),"verified");
        restore.run();
        assert data == null && nup.isFile() && !kept.exists() && !index(kept).exists();

        // A verified external selection leaves the user's file alone in both directions.
        g.gameDir = outside.getPath();
        Files.writeString(kept.toPath(),"archive");
        data = new JSONObject().put("local", kept.getName()).put("enabled",true);
        publish(c,g,Conversion.VERIFY_EXTERNAL,scratch,null,kept.getName());
        assert only(data) && kept.exists() && outside.isFile();
        refuse(() -> publish(c,g,Conversion.RESTORE,scratch,null,kept.getName()));
        assert publish(c,g,Conversion.USE_ORIGINAL,scratch,null,kept.getName()) == "archive".length();
        assert !kept.exists() && data == null && Files.readString(outside.toPath()).equals("original");
    }
}
'''
        with tempfile.TemporaryDirectory() as tmp:
            test = Path(tmp) / 'NxPlayback.java'
            test.write_text(text)
            subprocess.run(['javac', str(test)], check=True)
            subprocess.run(['java', '-ea', '-cp', tmp, 'NxPlayback', tmp], check=True)
