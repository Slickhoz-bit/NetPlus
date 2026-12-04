package io.github.slickhozbit.netplusstudy;

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;

import java.util.Calendar;
import java.util.Locale;

/** Daily study reminder: an inexact repeating alarm that fires ReminderReceiver. */
final class Reminders {
    private Reminders() { }

    private static SharedPreferences prefs(Context c) {
        return c.getSharedPreferences("reminder", Context.MODE_PRIVATE);
    }

    private static PendingIntent intent(Context c) {
        return PendingIntent.getBroadcast(c, 7, new Intent(c, ReminderReceiver.class),
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }

    static void set(Context c, int hour, int minute) {
        hour = Math.max(0, Math.min(23, hour));
        minute = Math.max(0, Math.min(59, minute));
        prefs(c).edit().putBoolean("on", true).putInt("h", hour).putInt("m", minute).apply();
        schedule(c, hour, minute);
    }

    static void cancel(Context c) {
        prefs(c).edit().putBoolean("on", false).apply();
        AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
        if (am != null) am.cancel(intent(c));
    }

    /** Re-arms the alarm after a reboot or app update, if the user turned it on. */
    static void restore(Context c) {
        SharedPreferences p = prefs(c);
        if (p.getBoolean("on", false)) schedule(c, p.getInt("h", 19), p.getInt("m", 0));
    }

    /** "HH:MM" when a reminder is on, otherwise "". */
    static String status(Context c) {
        SharedPreferences p = prefs(c);
        if (!p.getBoolean("on", false)) return "";
        return String.format(Locale.US, "%02d:%02d", p.getInt("h", 19), p.getInt("m", 0));
    }

    private static void schedule(Context c, int hour, int minute) {
        Calendar cal = Calendar.getInstance();
        cal.set(Calendar.HOUR_OF_DAY, hour);
        cal.set(Calendar.MINUTE, minute);
        cal.set(Calendar.SECOND, 0);
        cal.set(Calendar.MILLISECOND, 0);
        if (cal.getTimeInMillis() <= System.currentTimeMillis()) cal.add(Calendar.DAY_OF_YEAR, 1);
        AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
        if (am != null) {
            am.setInexactRepeating(AlarmManager.RTC_WAKEUP, cal.getTimeInMillis(), AlarmManager.INTERVAL_DAY, intent(c));
        }
    }
}
