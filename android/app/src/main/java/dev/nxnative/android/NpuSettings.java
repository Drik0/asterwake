package dev.nxnative.android;

import android.content.Context;
import java.util.function.Consumer;

final class NpuSettings {
    static final boolean AVAILABLE = BuildConfig.NX_HTP || BuildConfig.NX_HEXAGON;

    static boolean enabled(Context c, String id) {
        if (!AVAILABLE) return false;
        android.content.SharedPreferences p = Prefs.of(c);
        String key = Prefs.gameKey("npu_enabled", id);
        if (p.contains(key)) return p.getBoolean(key, false);
        // Honor choices made before the per-game switch was introduced.
        return p.getInt(Prefs.gameKey("npu_flow", id), 0) == 1
                || p.getInt(Prefs.gameKey("npu_fsr", id), 0) > 0;
    }

    static void enable(Context c, String id, boolean on) {
        Prefs.of(c).edit().putBoolean(Prefs.gameKey("npu_enabled", id), on).commit();
    }

    static Ui.Setting toggle(MainActivity a, String id, Runnable again) {
        boolean checked = enabled(a, id);
        String note = Tx.s(R.string.npu_enable_note);
        if (checked) {
            NpuPolicy.Workloads tasks = workloads(a, id);
            // These are requests for the next launch. Only the game can
            // confirm which processor actually ran a frame.
            if (tasks.power != 0)
                note += "\n" + Tx.s(R.string.npu_fsr) + " · " + Tx.s(tasks.power == 2 ? R.string.npu_burst : R.string.npu_auto);
            if (tasks.motion)
                note += "\n" + Tx.s(R.string.npu_motion) + " · " + Tx.s(R.string.npu_dsp);
            if (tasks.mlfg) note += "\n" + Tx.s(R.string.npu_mlfg);
            if (!tasks.graphics(true, true)) {
                if (BuildConfig.NX_FSR4 && BuildConfig.NX_HTP) {
                    note += "\n" + Tx.s(R.string.game_picture) + " → ";
                    if (!tasks.upscale)
                        note += Tx.s(Prefs.dlssGame(id) ? R.string.common_game_upscaler : R.string.common_upscaler) + " → ";
                    note += Tx.s(R.string.npu_fsr) + (tasks.upscale ? " → " + Tx.s(R.string.npu_auto) : "");
                }
                if (BuildConfig.NX_HEXAGON)
                    note += canUseMotion(a) ? "\n" + Tx.s(R.string.game_picture) + " → "
                            + Tx.s(R.string.npu_motion) + " → " + Tx.s(R.string.npu_dsp)
                            : "\n" + Tx.s(R.string.home_settings) + " → " + Tx.s(R.string.settings_frame_generation)
                            + " → " + Tx.s(R.string.game_performance);
            }
        }
        return new Ui.Setting(a, "⚡", Tx.s(R.string.npu_enable), null)
                .toggle(a, checked, (button, on) -> { enable(a, id, on); again.run(); if (on) offer(a, id); }).note(note);
    }

    static void offer(MainActivity a, String id) {
        if (NpuSetup.missing(a, workloads(a, id))) NpuSetup.feature(a, false);
    }

    private static int power(Context c, String id) {
        return BuildConfig.NX_HTP ? Prefs.of(c).getInt(Prefs.gameKey("npu_fsr", id), 1) : 0;
    }
    static boolean upscale(Context c, String id) {
        return BuildConfig.NX_FSR4 && (Prefs.dlssGame(id)
                ? GameUpscaler.dlssMode(c, id) == DlssTune.MODE_FSR4
                : GameUpscaler.mode(c, id) == GameUpscaler.MODE_FSR4);
    }

    private static boolean canUseMotion(Context c) {
        return NpuPolicy.canUseMotion(BuildConfig.NX_HEXAGON, Lsfg.on(c), Lsfg.quality(c));
    }

    private static boolean canUseMlfg(Context c, String id) {
        return Prefs.dlssGame(id) && Lsfg.on(c) && NpuDevice.mlfgArch() != 0;
    }

    static NpuPolicy.Workloads workloads(Context c, String id) {
        android.content.SharedPreferences p = Prefs.of(c);
        boolean on = enabled(c, id);
        boolean motion = on && canUseMotion(c) && p.getInt(Prefs.gameKey("npu_flow", id), 0) == 1;
        boolean mlfg = on && canUseMlfg(c, id) && p.getBoolean(Prefs.gameKey("npu_mlfg", id), false);
        return new NpuPolicy.Workloads(on, upscale(c, id), power(c, id), motion, mlfg);
    }

    private static void choice(MainActivity c, String id, Consumer<Ui.Setting> add, Runnable again, String key,
                               String label, String[] names, int def, String note) {
        int now = Prefs.of(c).getInt(key, def);
        Ui.Setting row = new Ui.Setting(c, "⚡", label, v -> new PadFocus.Builder(c).setTitle(label)
                .setSingleChoiceItems(names, now, (d, i) -> {
                    Prefs.of(c).edit().putInt(key, i).commit();
                    d.dismiss();
                    again.run();
                    if (i != 0 && key.equals(Prefs.gameKey("npu_fsr", id))) offer(c, id);
                }).show()).value(names[now]).chevron(c);
        add.accept(row.note(note));
    }
    static void rows(MainActivity c, String id, Consumer<Ui.Setting> add, Runnable again) {
        if (NpuSetup.missing(c, workloads(c, id)))
            add.accept(new Ui.Setting(c, "⚡", Tx.s(R.string.npu_support), v -> NpuSetup.feature(c, false))
                    .value(Tx.s(R.string.game_install)).chevron(c));
        NpuDevice.row(c, add, again);
        String gpu = Tx.s(R.string.npu_gpu);
        String key = Prefs.gameKey("npu_mlfg", id);
        boolean mlfg = canUseMlfg(c, id);
        boolean selected = mlfg && Prefs.of(c).getBoolean(key, false);
        if (!selected && BuildConfig.NX_HTP && upscale(c, id))
            choice(c, id, add, again, Prefs.gameKey("npu_fsr", id), Tx.s(R.string.npu_fsr),
                    new String[]{gpu, Tx.s(R.string.npu_auto), Tx.s(R.string.npu_burst)}, 1, Tx.s(R.string.game_experimental));
        if (mlfg)
            add.accept(new Ui.Setting(c, "⚡", Tx.s(R.string.npu_mlfg), null)
                    .toggle(c, selected, (button, on) -> {
                        Prefs.of(c).edit().putBoolean(key, on).commit();
                        again.run();
                        if (on) offer(c, id);
                    }).note(Tx.s(R.string.game_experimental) + (selected && upscale(c, id)
                            ? "\n" + Tx.s(R.string.npu_fsr) + " · " + gpu : "")));
        if (!selected && canUseMotion(c))
            choice(c, id, add, again, Prefs.gameKey("npu_flow", id), Tx.s(R.string.npu_motion),
                    new String[]{gpu, Tx.s(R.string.npu_dsp)}, 0, Tx.s(R.string.npu_motion_note));
    }
}
