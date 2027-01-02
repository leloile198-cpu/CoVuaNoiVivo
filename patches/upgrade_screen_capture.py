from pathlib import Path
import re, sys

root = Path(sys.argv[1])
main = root / "app/src/main/java/com/example/covuaoverlay/MainActivity.java"
service = root / "app/src/main/java/com/example/covuaoverlay/FloatingChessService.java"
manifest = root / "app/src/main/AndroidManifest.xml"
html = root / "app/src/main/assets/chess.html"

# MainActivity: request Android's one-time screen-capture consent before starting the overlay.
m = main.read_text(encoding="utf-8")
if "MediaProjectionManager" not in m:
    m = m.replace("import android.app.Activity;", "import android.app.Activity;\nimport android.media.projection.MediaProjectionManager;")
    m = m.replace("private static final int REQUEST_OVERLAY = 41;", "private static final int REQUEST_OVERLAY = 41;\n    private static final int REQUEST_CAPTURE = 42;")
    start = m.index("    private void startOverlayOrRequestPermission()")
    end = m.rindex("\n}")
    replacement = r'''
    private void startOverlayOrRequestPermission() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M && !Settings.canDrawOverlays(this)) {
            Intent i = new Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:" + getPackageName()));
            startActivityForResult(i, REQUEST_OVERLAY);
            Toast.makeText(this, "Hãy bật quyền hiển thị trên ứng dụng khác", Toast.LENGTH_LONG).show();
            return;
        }
        MediaProjectionManager manager = (MediaProjectionManager) getSystemService(MEDIA_PROJECTION_SERVICE);
        if (manager != null) {
            startActivityForResult(manager.createScreenCaptureIntent(), REQUEST_CAPTURE);
        } else {
            startChessService(RESULT_CANCELED, null);
        }
    }

    private void startChessService(int resultCode, Intent captureData) {
        Intent service = new Intent(this, FloatingChessService.class);
        if (captureData != null) {
            service.putExtra("capture_result_code", resultCode);
            service.putExtra("capture_data", captureData);
        }
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) startForegroundService(service);
        else startService(service);
        Toast.makeText(this, resultCode == RESULT_OK ? "Đã bật Bot nhìn màn hình" : "Đã mở bàn cờ (chưa bật quét màn hình)", Toast.LENGTH_LONG).show();
        finish();
    }

    @Override protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == REQUEST_OVERLAY) {
            if (Build.VERSION.SDK_INT < Build.VERSION_CODES.M || Settings.canDrawOverlays(this)) {
                startOverlayOrRequestPermission();
            } else {
                Toast.makeText(this, "Bạn chưa cấp quyền cửa sổ nổi", Toast.LENGTH_LONG).show();
            }
        } else if (requestCode == REQUEST_CAPTURE) {
            if (resultCode == RESULT_OK && data != null) startChessService(resultCode, data);
            else {
                Toast.makeText(this, "Bạn đã từ chối chia sẻ màn hình. Bot sẽ không quét được.", Toast.LENGTH_LONG).show();
                startChessService(RESULT_CANCELED, null);
            }
        }
    }
'''
    m = m[:start] + replacement + m[end:]
    main.write_text(m, encoding="utf-8")

# FloatingChessService: MediaProjection -> ImageReader -> base64 image callback to WebView.
s = service.read_text(encoding="utf-8")
if "class ScreenBotBridge" not in s:
    imports = """import android.graphics.Bitmap;
import android.media.Image;
import android.media.ImageReader;
import android.hardware.display.DisplayManager;
import android.hardware.display.VirtualDisplay;
import android.media.projection.MediaProjection;
import android.media.projection.MediaProjectionManager;
import android.os.Handler;
import android.os.HandlerThread;
import android.util.Base64;
import android.util.DisplayMetrics;
import android.webkit.JavascriptInterface;
import java.io.ByteArrayOutputStream;
import java.nio.ByteBuffer;
import android.content.pm.ServiceInfo;
"""
    s = s.replace("import android.graphics.Color;", "import android.graphics.Color;\n" + imports)
    s = s.replace("    private int overlaySize = 5;", """    private int overlaySize = 5;
    private MediaProjection screenProjection;
    private VirtualDisplay screenDisplay;
    private ImageReader screenReader;
    private HandlerThread screenThread;
    private Handler screenHandler;
    private volatile boolean screenCapturePending = false;""")
    s = s.replace("        startForeground(72, buildNotification());", """        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            startForeground(72, buildNotification(), ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION);
        } else {
            startForeground(72, buildNotification());
        }""")
    s = s.replace('''    @Override public int onStartCommand(Intent intent, int flags, int startId) {
        if (intent != null && "STOP".equals(intent.getAction())) stopSelf();
        return START_STICKY;
    }''', '''    @Override public int onStartCommand(Intent intent, int flags, int startId) {
        if (intent != null && "STOP".equals(intent.getAction())) { stopSelf(); return START_NOT_STICKY; }
        if (intent != null && intent.hasExtra("capture_result_code")) {
            int resultCode = intent.getIntExtra("capture_result_code", RESULT_CANCELED);
            Intent data = intent.getParcelableExtra("capture_data");
            if (data != null && resultCode == RESULT_OK) startScreenCapture(resultCode, data);
        }
        return START_STICKY;
    }''')
    s = s.replace('''        webView.setWebChromeClient(new WebChromeClient());''', '''        webView.setWebChromeClient(new WebChromeClient());
        webView.addJavascriptInterface(new ScreenBotBridge(), "AndroidBot");''')
    methods = r'''
    private final class ScreenBotBridge {
        @JavascriptInterface public boolean isReady() { return screenProjection != null && screenReader != null; }
        @JavascriptInterface public void requestCapture() {
            if (screenProjection == null || screenReader == null) {
                sendCaptureError("Chưa cấp quyền chia sẻ màn hình. Hãy đóng và mở lại ứng dụng để cấp quyền.");
                return;
            }
            screenCapturePending = true;
        }
    }

    private void sendCaptureError(String message) {
        if (webView == null) return;
        String safe = message.replace("\\", "\\\\").replace("'", "\\'");
        webView.post(() -> webView.evaluateJavascript("window.onAndroidScreenCaptureError && window.onAndroidScreenCaptureError('" + safe + "')", null));
    }

    private void startScreenCapture(int resultCode, Intent data) {
        try {
            MediaProjectionManager manager = (MediaProjectionManager) getSystemService(MEDIA_PROJECTION_SERVICE);
            screenProjection = manager.getMediaProjection(resultCode, data);
            DisplayMetrics metrics = new DisplayMetrics();
            windowManager.getDefaultDisplay().getRealMetrics(metrics);
            int width = metrics.widthPixels, height = metrics.heightPixels, density = metrics.densityDpi;
            screenReader = ImageReader.newInstance(width, height, PixelFormat.RGBA_8888, 2);
            screenThread = new HandlerThread("ChessScreenCapture");
            screenThread.start();
            screenHandler = new Handler(screenThread.getLooper());
            screenReader.setOnImageAvailableListener(reader -> {
                Image image = reader.acquireLatestImage();
                if (image == null) return;
                if (!screenCapturePending) { image.close(); return; }
                screenCapturePending = false;
                try {
                    Image.Plane plane = image.getPlanes()[0];
                    ByteBuffer buffer = plane.getBuffer();
                    int pixelStride = plane.getPixelStride();
                    int rowStride = plane.getRowStride();
                    int paddedWidth = width + (rowStride - pixelStride * width) / pixelStride;
                    Bitmap padded = Bitmap.createBitmap(paddedWidth, height, Bitmap.Config.ARGB_8888);
                    buffer.rewind();
                    padded.copyPixelsFromBuffer(buffer);
                    Bitmap frame = Bitmap.createBitmap(padded, 0, 0, width, height);
                    ByteArrayOutputStream bytes = new ByteArrayOutputStream();
                    frame.compress(Bitmap.CompressFormat.JPEG, 68, bytes);
                    String encoded = Base64.encodeToString(bytes.toByteArray(), Base64.NO_WRAP);
                    frame.recycle();
                    padded.recycle();
                    if (webView != null) {
                        String payload = "data:image/jpeg;base64," + encoded;
                        webView.post(() -> webView.evaluateJavascript("window.onAndroidScreenCaptured && window.onAndroidScreenCaptured('" + payload + "')", null));
                    }
                } catch (Exception e) {
                    sendCaptureError("Không xử lý được ảnh màn hình: " + e.getMessage());
                } finally {
                    image.close();
                }
            }, screenHandler);
            screenDisplay = screenProjection.createVirtualDisplay("ChessBotScreen", width, height, density,
                    DisplayManager.VIRTUAL_DISPLAY_FLAG_AUTO_MIRROR, screenReader.getSurface(), null, screenHandler);
            screenProjection.registerCallback(new MediaProjection.Callback() {
                @Override public void onStop() { releaseScreenCapture(); }
            }, screenHandler);
        } catch (Exception e) {
            sendCaptureError("Không khởi động được quét màn hình: " + e.getMessage());
        }
    }

    private void releaseScreenCapture() {
        screenCapturePending = false;
        if (screenDisplay != null) { screenDisplay.release(); screenDisplay = null; }
        if (screenReader != null) { screenReader.close(); screenReader = null; }
        if (screenProjection != null) { screenProjection.stop(); screenProjection = null; }
        if (screenThread != null) { screenThread.quitSafely(); screenThread = null; screenHandler = null; }
    }

'''
    s = s.replace("    private void createNotificationChannel() {", methods + "    private void createNotificationChannel() {")
    s = s.replace("    @Override public void onDestroy() {", "    @Override public void onDestroy() {\n        releaseScreenCapture();")
    service.write_text(s, encoding="utf-8")

# Android manifest permissions and mediaProjection service type.
man = manifest.read_text(encoding="utf-8")
if "android.permission.FOREGROUND_SERVICE_MEDIA_PROJECTION" not in man:
    man = man.replace("<manifest", '<manifest', 1)
    insert = '\n    <uses-permission android:name="android.permission.FOREGROUND_SERVICE" />\n    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_MEDIA_PROJECTION" />'
    pos = man.find(">")
    man = man[:pos+1] + insert + man[pos+1:]
service_pattern = re.compile(r'<service\b([^>]*FloatingChessService[^>]*)>', re.S)
match = service_pattern.search(man)
if match:
    attrs = match.group(1)
    if "android:foregroundServiceType" not in attrs:
        attrs += ' android:foregroundServiceType="mediaProjection"'
    man = man[:match.start()] + "<service" + attrs + ">" + man[match.end():]
manifest.write_text(man, encoding="utf-8")

# Wire both versions of the Bot UI to the asynchronous Android screen capture callback.
h = html.read_text(encoding="utf-8")
if "onAndroidScreenCaptured" not in h:
    js = r"""
// Native live-screen capture bridge. Android sends the captured frame asynchronously.
(function(){
  function setBotStatus(t){
    ['visionMeta','screenBotStatus'].forEach(id=>{const e=document.getElementById(id);if(e)e.textContent=t;});
    const s=document.getElementById('visionStatus');if(s)s.textContent='● '+t;
  }
  function askAndroidCapture(){
    const bridge=window.AndroidBot;
    if(bridge && typeof bridge.requestCapture==='function'){
      setBotStatus('Đang chụp màn hình điện thoại…');
      bridge.requestCapture();
    }else{
      setBotStatus('Chưa có cầu nối Android. Cần cài bản APK mới và cấp quyền chia sẻ màn hình.');
    }
  }
  window.onAndroidScreenCaptured=async function(dataUrl){
    try{
      if(typeof analyzeBoardImageDataUrl==='function'){
        const info=await analyzeBoardImageDataUrl(dataUrl);
        if(info){
          setBotStatus('Đã chụp màn hình '+info.width+'×'+info.height+'; vùng quét có khoảng '+info.nonEmptyCount+' ô tương phản. Cần xác nhận thế cờ trước khi dùng.');
          if(typeof requestHint==='function') await requestHint();
        }
      }else{
        const p=document.getElementById('screenBotPreview')||document.getElementById('visionPreview');
        if(p){p.src=dataUrl;p.style.display='block';p.classList.add('show');}
        setBotStatus('Đã chụp được màn hình.');
      }
    }catch(e){setBotStatus('Đã chụp ảnh nhưng phân tích lỗi: '+e.message);}
  };
  window.onAndroidScreenCaptureError=function(message){setBotStatus(message);};
  ['scanScreenBtn','screenBotScan'].forEach(id=>{
    const old=document.getElementById(id);if(!old)return;
    const fresh=old.cloneNode(true);old.replaceWith(fresh);
    fresh.addEventListener('click',askAndroidCapture);
  });
})();
"""
    idx = h.rfind("</script>")
    if idx < 0: raise SystemExit("Không tìm thấy thẻ script trong chess.html")
    h = h[:idx] + js + "\n" + h[idx:]
    html.write_text(h, encoding="utf-8")

print("Integrated Android MediaProjection screen capture bridge.")
