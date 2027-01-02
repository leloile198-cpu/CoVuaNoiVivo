package com.example.covuaoverlay;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.PixelFormat;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.IBinder;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.WindowManager;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.SeekBar;
import android.widget.TextView;

public class FloatingChessService extends Service {
    private static final String CHANNEL_ID = "chess_overlay_running";
    private WindowManager windowManager;
    private WindowManager.LayoutParams windowParams;
    private FrameLayout root;
    private LinearLayout panel;
    private WebView webView;
    private TextView bubble;
    private boolean collapsed = false;
    private float downRawX, downRawY;
    private int startX, startY;
    private float overlayAlpha = 1.0f;
    private int overlaySize = 5;

    @Override public void onCreate() {
        super.onCreate();
        createNotificationChannel();
        startForeground(72, buildNotification());
        windowManager = (WindowManager) getSystemService(WINDOW_SERVICE);
        createOverlay();
    }

    @Override public int onStartCommand(Intent intent, int flags, int startId) {
        if (intent != null && "STOP".equals(intent.getAction())) stopSelf();
        return START_STICKY;
    }

    private int dp(float value) { return (int) (value * getResources().getDisplayMetrics().density + 0.5f); }

    private GradientDrawable rounded(int color, int strokeColor, int radius) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color);
        d.setCornerRadius(dp(radius));
        d.setStroke(dp(1), strokeColor);
        return d;
    }

    private TextView label(String value, float size, int color, boolean bold) {
        TextView t = new TextView(this);
        t.setText(value);
        t.setTextSize(size);
        t.setTextColor(color);
        if (bold) t.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        t.setGravity(Gravity.CENTER);
        return t;
    }

    private Button smallButton(String value) {
        Button b = new Button(this);
        b.setText(value);
        b.setTextSize(11);
        b.setTextColor(Color.WHITE);
        b.setAllCaps(false);
        b.setPadding(dp(4), 0, dp(4), 0);
        b.setMinWidth(dp(34));
        b.setMinimumWidth(dp(34));
        b.setMinHeight(dp(34));
        b.setMinimumHeight(dp(34));
        b.setBackground(rounded(Color.rgb(49, 68, 85), Color.rgb(87, 111, 132), 8));
        return b;
    }

    private void createOverlay() {
        root = new FrameLayout(this);
        root.setBackground(rounded(Color.rgb(20, 30, 41), Color.rgb(89, 119, 143), 16));
        root.setClipToOutline(true);

        panel = new LinearLayout(this);
        panel.setOrientation(LinearLayout.VERTICAL);
        panel.setPadding(dp(7), dp(6), dp(7), dp(7));
        root.addView(panel, new FrameLayout.LayoutParams(-1, -1));

        LinearLayout header = new LinearLayout(this);
        header.setOrientation(LinearLayout.HORIZONTAL);
        header.setGravity(Gravity.CENTER_VERTICAL);
        header.setPadding(dp(3), 0, 0, dp(4));
        TextView title = label("♞  Cờ vua AI", 13, Color.WHITE, true);
        title.setGravity(Gravity.CENTER_VERTICAL | Gravity.LEFT);
        header.addView(title, new LinearLayout.LayoutParams(0, dp(38), 1));
        title.setOnTouchListener(this::handleDrag);

        Button white = smallButton("Trắng");
        Button black = smallButton("Đen");
        Button shrink = smallButton("—");
        Button close = smallButton("×");
        header.addView(white);
        header.addView(black);
        header.addView(shrink);
        header.addView(close);
        panel.addView(header, new LinearLayout.LayoutParams(-1, dp(40)));

        LinearLayout sizeRow = new LinearLayout(this);
        sizeRow.setOrientation(LinearLayout.HORIZONTAL);
        sizeRow.setGravity(Gravity.CENTER_VERTICAL);
        TextView sizeLabel = label("Kích thước:", 10, Color.LTGRAY, false);
        sizeLabel.setGravity(Gravity.CENTER_VERTICAL | Gravity.LEFT);
        sizeRow.addView(sizeLabel, new LinearLayout.LayoutParams(dp(76), dp(34)));
        Button size2 = smallButton("2×2");
        Button size4 = smallButton("4×4");
        Button size5 = smallButton("5×5");
        LinearLayout.LayoutParams sizeButtonParams = new LinearLayout.LayoutParams(0, dp(34), 1);
        sizeButtonParams.setMargins(dp(2), 0, dp(2), 0);
        sizeRow.addView(size2, sizeButtonParams);
        sizeRow.addView(size4, sizeButtonParams);
        sizeRow.addView(size5, sizeButtonParams);
        panel.addView(sizeRow, new LinearLayout.LayoutParams(-1, dp(36)));
        size2.setOnClickListener(v -> setOverlaySize(2));
        size4.setOnClickListener(v -> setOverlaySize(4));
        size5.setOnClickListener(v -> setOverlaySize(5));

        LinearLayout opacityRow = new LinearLayout(this);
        opacityRow.setOrientation(LinearLayout.HORIZONTAL);
        opacityRow.setGravity(Gravity.CENTER_VERTICAL);
        opacityRow.setPadding(dp(5), 0, dp(5), dp(3));
        TextView opacityLabel = label("Độ đậm 100%", 10, Color.WHITE, false);
        opacityLabel.setGravity(Gravity.CENTER_VERTICAL | Gravity.LEFT);
        opacityRow.addView(opacityLabel, new LinearLayout.LayoutParams(dp(88), dp(30)));
        SeekBar opacity = new SeekBar(this);
        opacity.setMax(80);
        opacity.setProgress(80);
        opacityRow.addView(opacity, new LinearLayout.LayoutParams(0, dp(30), 1));
        opacity.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override public void onProgressChanged(SeekBar seekBar, int progress, boolean fromUser) {
                overlayAlpha = 0.20f + (progress / 100.0f);
                root.setAlpha(overlayAlpha);
                opacityLabel.setText("Độ đậm " + (20 + progress) + "%");
            }
            @Override public void onStartTrackingTouch(SeekBar seekBar) { }
            @Override public void onStopTrackingTouch(SeekBar seekBar) { }
        });
        panel.addView(opacityRow, new LinearLayout.LayoutParams(-1, dp(32)));

        webView = new WebView(this);
        webView.setBackgroundColor(Color.TRANSPARENT);
        webView.setVerticalScrollBarEnabled(true);
        webView.setHorizontalScrollBarEnabled(false);
        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(true);
        settings.setLoadsImagesAutomatically(true);
        webView.setWebChromeClient(new WebChromeClient());
        webView.setWebViewClient(new WebViewClient() {
            @Override public void onPageFinished(WebView view, String url) {
                String js = "(function(){document.body.classList.add('mini-mode');" +
                        "var top=document.querySelector('.topbar');if(top)top.style.display='none';" +
                        "var side=document.querySelector('.side-panel');if(side)side.style.display='none';" +
                        "document.documentElement.style.background='transparent';" +
                        "document.body.style.padding='0';document.body.style.background='transparent';" +
                        "document.body.style.minHeight='0';document.body.style.height='auto';document.body.style.overflowY='auto';document.body.style.overflowX='hidden';" +
                        "var m=document.querySelector('main');if(m){m.style.position='static';m.style.width='100%';m.style.maxWidth='none';m.style.margin='0';m.style.border='0';m.style.borderRadius='0';m.style.boxShadow='none';m.style.overflow='visible';}" +
                        "var p=document.querySelector('.panel');if(p){p.style.padding='5px';p.style.background='transparent';p.style.border='0';p.style.boxShadow='none';}" +
                        "var f=document.querySelector('.board-frame');if(f){f.style.padding='4px';f.style.maxWidth='none';}" +
                        "var c=document.querySelector('.controls');if(c){c.style.marginTop='6px';c.style.gap='4px';}" +
                        "document.querySelectorAll('.btn').forEach(function(b){b.style.minHeight='30px';b.style.padding='5px 7px';b.style.fontSize='11px';});" +
                        "})();";
                view.evaluateJavascript(js, null);
            }
        });
        panel.addView(webView, new LinearLayout.LayoutParams(-1, 0, 1));
        webView.loadUrl("file:///android_asset/chess.html");

        bubble = label("♟", 29, Color.WHITE, true);
        bubble.setBackground(rounded(Color.rgb(24, 137, 105), Color.rgb(132, 230, 196), 30));
        bubble.setVisibility(View.GONE);
        bubble.setOnTouchListener((v, event) -> {
            if (event.getAction() == MotionEvent.ACTION_DOWN) {
                downRawX = event.getRawX(); downRawY = event.getRawY();
                startX = windowParams.x; startY = windowParams.y;
                return true;
            } else if (event.getAction() == MotionEvent.ACTION_MOVE) {
                moveWindow(event); return true;
            } else if (event.getAction() == MotionEvent.ACTION_UP) {
                float dx = Math.abs(event.getRawX() - downRawX), dy = Math.abs(event.getRawY() - downRawY);
                if (dx < dp(8) && dy < dp(8)) expandPanel();
                return true;
            }
            return true;
        });
        root.addView(bubble, new FrameLayout.LayoutParams(-1, -1));

        white.setOnClickListener(v -> runJs("document.getElementById('playWhite').click();"));
        black.setOnClickListener(v -> runJs("document.getElementById('playBlack').click();"));
        shrink.setOnClickListener(v -> collapsePanel());
        close.setOnClickListener(v -> stopSelf());

        int screenWidth = getResources().getDisplayMetrics().widthPixels;
        int width = Math.min(dp(340), screenWidth - dp(20));
        windowParams = new WindowManager.LayoutParams(width, dp(512),
                Build.VERSION.SDK_INT >= Build.VERSION_CODES.O ? WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY : WindowManager.LayoutParams.TYPE_PHONE,
                WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL | WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN,
                PixelFormat.TRANSLUCENT);
        windowParams.gravity = Gravity.TOP | Gravity.START;
        windowParams.x = Math.max(dp(8), screenWidth - width - dp(12));
        windowParams.y = dp(120);
        try { windowManager.addView(root, windowParams); }
        catch (Exception e) { stopSelf(); }
    }

    private boolean handleDrag(View view, MotionEvent event) {
        if (event.getAction() == MotionEvent.ACTION_DOWN) {
            downRawX = event.getRawX(); downRawY = event.getRawY();
            startX = windowParams.x; startY = windowParams.y;
            return true;
        } else if (event.getAction() == MotionEvent.ACTION_MOVE) {
            moveWindow(event); return true;
        }
        return true;
    }

    private void moveWindow(MotionEvent event) {
        windowParams.x = startX + (int) (event.getRawX() - downRawX);
        windowParams.y = startY + (int) (event.getRawY() - downRawY);
        try { windowManager.updateViewLayout(root, windowParams); } catch (Exception ignored) { }
    }

    private void setOverlaySize(int size) {
        if (collapsed || root == null) return;
        overlaySize = size;
        int widthDp = size == 2 ? 180 : (size == 4 ? 260 : 320);
        int heightDp = size == 2 ? 300 : (size == 4 ? 420 : 500);
        int screenWidth = getResources().getDisplayMetrics().widthPixels;
        windowParams.width = Math.min(dp(widthDp), screenWidth - dp(12));
        windowParams.height = dp(heightDp);
        try { windowManager.updateViewLayout(root, windowParams); } catch (Exception ignored) { }
    }

    private void collapsePanel() {
        if (collapsed || root == null) return;
        collapsed = true;
        panel.setVisibility(View.GONE);
        bubble.setVisibility(View.VISIBLE);
        windowParams.width = dp(58);
        windowParams.height = dp(58);
        try { windowManager.updateViewLayout(root, windowParams); } catch (Exception ignored) { }
    }

    private void expandPanel() {
        if (!collapsed || root == null) return;
        collapsed = false;
        panel.setVisibility(View.VISIBLE);
        bubble.setVisibility(View.GONE);
        setOverlaySize(overlaySize);
    }

    private void runJs(String js) {
        if (webView != null) webView.post(() -> webView.evaluateJavascript(js, null));
    }

    private void createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            NotificationChannel channel = new NotificationChannel(CHANNEL_ID, "Cửa sổ cờ vua", NotificationManager.IMPORTANCE_LOW);
            channel.setDescription("Thông báo khi bàn cờ nổi đang hoạt động");
            NotificationManager nm = getSystemService(NotificationManager.class);
            if (nm != null) nm.createNotificationChannel(channel);
        }
    }

    private Notification buildNotification() {
        Intent stop = new Intent(this, FloatingChessService.class);
        stop.setAction("STOP");
        int flags = PendingIntent.FLAG_UPDATE_CURRENT;
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) flags |= PendingIntent.FLAG_IMMUTABLE;
        PendingIntent pending = PendingIntent.getService(this, 73, stop, flags);
        Notification.Builder builder = Build.VERSION.SDK_INT >= Build.VERSION_CODES.O
                ? new Notification.Builder(this, CHANNEL_ID) : new Notification.Builder(this);
        return builder.setSmallIcon(android.R.drawable.ic_menu_compass)
                .setContentTitle("Cờ vua AI đang nổi")
                .setContentText("Chạm nút Tắt để đóng bàn cờ nổi")
                .setOngoing(true)
                .addAction(android.R.drawable.ic_menu_close_clear_cancel, "Tắt", pending)
                .build();
    }

    @Override public void onDestroy() {
        if (webView != null) { webView.stopLoading(); webView.loadUrl("about:blank"); webView.destroy(); webView = null; }
        if (root != null && windowManager != null) {
            try { windowManager.removeView(root); } catch (Exception ignored) { }
            root = null;
        }
        stopForeground(true);
        super.onDestroy();
    }

    @Override public IBinder onBind(Intent intent) { return null; }
}
