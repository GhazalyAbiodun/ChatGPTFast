package com.chatgpt.fast;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.Service;
import android.content.Intent;
import android.os.Build;
import android.os.IBinder;
import android.util.Log;

/**
 * Keeps the app process in the foreground priority bucket so the WebView and
 * the page it is showing survive Home/resume without being killed.
 */
public class KeepAliveService extends Service {

    private static final String TAG = "ChatGPTFast";
    static final String CHANNEL_ID = "chatgpt_fast_keepalive";
    static final int NOTIFICATION_ID = 1002;

    @Override
    public void onCreate() {
        super.onCreate();
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            NotificationChannel channel = new NotificationChannel(
                    CHANNEL_ID, "ChatGPT", NotificationManager.IMPORTANCE_LOW);
            NotificationManager manager = getSystemService(NotificationManager.class);
            if (manager != null) {
                manager.createNotificationChannel(channel);
            }
        }

        Notification.Builder builder;
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            builder = new Notification.Builder(this, CHANNEL_ID);
        } else {
            builder = new Notification.Builder(this);
        }

        Notification notification = builder
                .setSmallIcon(R.drawable.ic_stat_notify)
                .setContentTitle("ChatGPT")
                .setContentText("Keeping your chat ready")
                .setOngoing(true)
                .setCategory(Notification.CATEGORY_SERVICE)
                .setPriority(Notification.PRIORITY_LOW)
                .build();

        /* An OEM restriction must not crash the service and leave the process killable. */
        try {
            startForeground(NOTIFICATION_ID, notification);
        } catch (Exception error) {
            Log.w(TAG, "foreground start failed; restore layers still available", error);
        }
    }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        return START_STICKY;
    }

    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }
}
