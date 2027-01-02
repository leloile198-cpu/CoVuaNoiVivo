import sys
from pathlib import Path

root = Path(sys.argv[1])
manifest = root / "app/src/main/AndroidManifest.xml"
main = root / "app/src/main/java/com/example/covuaoverlay/MainActivity.java"
floating = root / "app/src/main/java/com/example/covuaoverlay/FloatingChessService.java"
service = root / "app/src/main/java/com/example/covuaoverlay/ScreenCaptureService.java"
html = root / "app/src/main/assets/chess.html"

m = manifest.read_text(encoding="utf-8")
for perm in ("android.permission.FOREGROUND_SERVICE", "android.permission.FOREGROUND_SERVICE_MEDIA_PROJECTION"):
    tag = f'<uses-permission android:name="{perm}" />'
    if perm not in m:
        m = m.replace("<application", tag + "\n    <application", 1)
service_tag = '<service android:name=".ScreenCaptureService" android:exported="false" android:foregroundServiceType="mediaProjection" />'
if ".ScreenCaptureService" not in m:
    m = m.replace("</application>", "        " + service_tag + "\n    </application>", 1)
manifest.write_text(m, encoding="utf-8")

a = main.read_text(encoding="utf-8")
if "REQUEST_SCREEN_CAPTURE" not in a:
    a = a.replace("import android.app.Activity;", "import android.app.Activity;\nimport android.media.projection.MediaProjectionManager;")
    a = a.replace("private static final int REQUEST_OVERLAY = 41;", "private static final int REQUEST_OVERLAY = 41;\n    private static final int REQUEST_SCREEN_CAPTURE = 42;")
    start = a.index("    private void startOverlayOrRequestPermission() {")
    end = a.index("\n    @Override protected void onActivityResult", start)
    new_method = r'''    private void startOverlayOrRequestPermission() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M && !Settings.canDrawOverlays(this)) {
            Intent i = new Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:" + getPackageName()));
            startActivityForResult(i, REQUEST_OVERLAY);
            Toast.makeText(this, "Hãy bật quyền hiển thị trên ứng dụng khác", Toast.LENGTH_LONG).show();
            return;
        }
        MediaProjectionManager manager = (MediaProjectionManager) getSystemService(MEDIA_PROJECTION_SERVICE);
        if (manager != null) {
            try {
                startActivityForResult(manager.createScreenCaptureIntent(), REQUEST_SCREEN_CAPTURE);
                Toast.makeText(this, "Cho phép Cờ Vua AI ghi/chia sẻ màn hình để bot quan sát bàn cờ", Toast.LENGTH_LONG).show();
                return;
            } catch (Exception ignored) { }
        }
        startAppServices(null, 0);
    }

    private void startAppServices(Intent captureData, int resultCode) {
        if (captureData != null && resultCode == RESULT_OK) {
            Intent capture = new Intent(this, ScreenCaptureService.class);
            capture.putExtra(ScreenCaptureService.EXTRA_RESULT_CODE, resultCode);
            capture.putExtra(ScreenCaptureService.EXTRA_RESULT_DATA, captureData);
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) startForegroundService(capture); else startService(capture);
        }
        Intent overlay = new Intent(this, FloatingChessService.class);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) startForegroundService(overlay); else startService(overlay);
        Toast.makeText(this, captureData == null ? "Bàn cờ nổi đã mở (chưa bật quyền nhìn màn hình)" : "Bot đã được cấp quyền nhìn màn hình", Toast.LENGTH_SHORT).show();
        finish();
    }
'''
    a = a[:start] + new_method + a[end:]
    start = a.index("    @Override protected void onActivityResult")
    end = a.index("\n    }\n}", start) + len("\n    }")
    new_result = r'''    @Override protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == REQUEST_OVERLAY) {
            if (Build.VERSION.SDK_INT < Build.VERSION_CODES.M || Settings.canDrawOverlays(this)) {
                startOverlayOrRequestPermission();
            } else {
                Toast.makeText(this, "Bạn chưa cấp quyền cửa sổ nổi", Toast.LENGTH_LONG).show();
            }
        } else if (requestCode == REQUEST_SCREEN_CAPTURE) {
            if (resultCode == RESULT_OK && data != null) {
                startAppServices(data, resultCode);
            } else {
                Toast.makeText(this, "Bạn đã từ chối quyền nhìn màn hình. Bàn cờ vẫn mở nhưng bot không thể tự quét.", Toast.LENGTH_LONG).show();
                startAppServices(null, 0);
            }
        }
    }'''
    a = a[:start] + new_result + a[end:]
    main.write_text(a, encoding="utf-8")

f = floating.read_text(encoding="utf-8")
if "new AndroidBotBridge()" not in f:
    f = f.replace("import android.webkit.WebChromeClient;", "import android.webkit.WebChromeClient;\nimport android.webkit.JavascriptInterface;")
    f = f.replace('        webView.setWebChromeClient(new WebChromeClient());', '''        webView.setWebChromeClient(new WebChromeClient());
        webView.addJavascriptInterface(new AndroidBotBridge(), "AndroidBot");''')
    insert_at = f.index("    private boolean handleDrag(")
    bridge = r'''    private final class AndroidBotBridge {
        @JavascriptInterface
        public String captureBoardBase64() {
            return ScreenCaptureService.getLatestFrameBase64();
        }
        @JavascriptInterface
        public boolean isCaptureReady() {
            return ScreenCaptureService.getLatestFrameBase64() != null;
        }
    }

'''
    f = f[:insert_at] + bridge + f[insert_at:]
    f = f.replace("    @Override public void onDestroy() {", "    @Override public void onDestroy() {\n        try { stopService(new Intent(this, ScreenCaptureService.class)); } catch (Exception ignored) { }")
    floating.write_text(f, encoding="utf-8")

java = r'''package com.example.covuaoverlay;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.content.pm.ServiceInfo;
import android.graphics.Bitmap;
import android.graphics.PixelFormat;
import android.hardware.display.DisplayManager;
import android.hardware.display.VirtualDisplay;
import android.media.Image;
import android.media.ImageReader;
import android.media.projection.MediaProjection;
import android.media.projection.MediaProjectionManager;
import android.os.Build;
import android.os.Handler;
import android.os.HandlerThread;
import android.os.IBinder;

import java.io.ByteArrayOutputStream;
import java.nio.ByteBuffer;
import java.util.Base64;

public class ScreenCaptureService extends Service {
    public static final String EXTRA_RESULT_CODE = "screen_result_code";
    public static final String EXTRA_RESULT_DATA = "screen_result_data";
    private static volatile String latestFrameBase64;
    private MediaProjection projection;
    private VirtualDisplay virtualDisplay;
    private ImageReader imageReader;
    private HandlerThread thread;
    private Handler handler;
    private long lastFrameAt = 0L;
    private static final String CHANNEL = "chess_screen_capture";

    public static String getLatestFrameBase64() { return latestFrameBase64; }

    @Override public void onCreate() {
        super.onCreate();
        NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O && nm != null) {
            nm.createNotificationChannel(new NotificationChannel(CHANNEL, "Bot nhìn màn hình", NotificationManager.IMPORTANCE_LOW));
        }
    }

    @Override public int onStartCommand(Intent intent, int flags, int startId) {
        if (projection != null) return START_STICKY;
        if (intent == null) { stopSelf(); return START_NOT_STICKY; }
        int resultCode = intent.getIntExtra(EXTRA_RESULT_CODE, 0);
        Intent data;
        if (Build.VERSION.SDK_INT >= 33) data = intent.getParcelableExtra(EXTRA_RESULT_DATA, Intent.class);
        else data = intent.getParcelableExtra(EXTRA_RESULT_DATA);
        if (data == null || resultCode != android.app.Activity.RESULT_OK) { stopSelf(); return START_NOT_STICKY; }

        Notification.Builder nb = Build.VERSION.SDK_INT >= Build.VERSION_CODES.O
                ? new Notification.Builder(this, CHANNEL) : new Notification.Builder(this);
        Notification notification = nb.setSmallIcon(android.R.drawable.ic_menu_view)
                .setContentTitle("Cờ Vua AI đang quan sát màn hình")
                .setContentText("Chạm dừng chia sẻ màn hình trong thông báo hệ thống để kết thúc")
                .setOngoing(true).build();
        if (Build.VERSION.SDK_INT >= 29) {
            startForeground(73, notification, ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION);
        } else {
            startForeground(73, notification);
        }

        try {
            MediaProjectionManager manager = (MediaProjectionManager) getSystemService(Context.MEDIA_PROJECTION_SERVICE);
            projection = manager.getMediaProjection(resultCode, data);
            if (projection == null) throw new IllegalStateException("MediaProjection unavailable");
            thread = new HandlerThread("ChessScreenCapture");
            thread.start();
            handler = new Handler(thread.getLooper());

            android.util.DisplayMetrics metrics = new android.util.DisplayMetrics();
            android.view.WindowManager wm = (android.view.WindowManager) getSystemService(WINDOW_SERVICE);
            if (Build.VERSION.SDK_INT >= 30) {
                android.view.Display display = getDisplay();
                if (display != null) display.getRealMetrics(metrics); else wm.getDefaultDisplay().getRealMetrics(metrics);
            } else {
                wm.getDefaultDisplay().getRealMetrics(metrics);
            }
            int width = metrics.widthPixels, height = metrics.heightPixels, density = metrics.densityDpi;
            imageReader = ImageReader.newInstance(width, height, PixelFormat.RGBA_8888, 3);
            imageReader.setOnImageAvailableListener(this::onImageAvailable, handler);
            projection.registerCallback(new MediaProjection.Callback() {
                @Override public void onStop() { stopSelf(); }
            }, handler);
            virtualDisplay = projection.createVirtualDisplay("ChessBotScreen", width, height, density,
                    DisplayManager.VIRTUAL_DISPLAY_FLAG_AUTO_MIRROR, imageReader.getSurface(), null, handler);
        } catch (Exception e) {
            stopSelf();
            return START_NOT_STICKY;
        }
        return START_STICKY;
    }

    private void onImageAvailable(ImageReader reader) {
        Image image = null;
        try {
            image = reader.acquireLatestImage();
            if (image == null) return;
            long now = System.currentTimeMillis();
            if (now - lastFrameAt < 850) { image.close(); return; }
            lastFrameAt = now;
            Image.Plane plane = image.getPlanes()[0];
            ByteBuffer buffer = plane.getBuffer();
            int pixelStride = plane.getPixelStride();
            int rowStride = plane.getRowStride();
            int rowPadding = rowStride - pixelStride * image.getWidth();
            int paddedWidth = image.getWidth() + rowPadding / pixelStride;
            Bitmap padded = Bitmap.createBitmap(paddedWidth, image.getHeight(), Bitmap.Config.ARGB_8888);
            buffer.rewind();
            padded.copyPixelsFromBuffer(buffer);
            Bitmap cropped = Bitmap.createBitmap(padded, 0, 0, image.getWidth(), image.getHeight());
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            cropped.compress(Bitmap.CompressFormat.JPEG, 72, out);
            latestFrameBase64 = Base64.getEncoder().encodeToString(out.toByteArray());
            padded.recycle();
            if (cropped != padded) cropped.recycle();
            out.close();
        } catch (Exception ignored) {
        } finally {
            if (image != null) image.close();
        }
    }

    @Override public void onDestroy() {
        latestFrameBase64 = null;
        try { if (virtualDisplay != null) virtualDisplay.release(); } catch (Exception ignored) { }
        try { if (imageReader != null) { imageReader.setOnImageAvailableListener(null, null); imageReader.close(); } } catch (Exception ignored) { }
        try { if (projection != null) projection.stop(); } catch (Exception ignored) { }
        if (thread != null) { thread.quitSafely(); thread = null; }
        stopForeground(true);
        super.onDestroy();
    }

    @Override public IBinder onBind(Intent intent) { return null; }
}
'''
service.write_text(java, encoding="utf-8")
h = html.read_text(encoding="utf-8")
h = h.replace("data:image/png;base64,", "data:image/jpeg;base64,")
html.write_text(h, encoding="utf-8")
print("Đã thêm MediaProjection capture service, quyền Android và JavaScript bridge.")
