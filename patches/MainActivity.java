package com.example.covuaoverlay;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.provider.Settings;
import android.view.Gravity;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;

public class MainActivity extends Activity {
    private static final int REQUEST_OVERLAY = 41;
    private int dp(float v) { return (int)(v * getResources().getDisplayMetrics().density + .5f); }
    private GradientDrawable shape(int color, int stroke, int radius) {
        GradientDrawable d = new GradientDrawable(GradientDrawable.Orientation.TL_BR,
                new int[]{color, Color.rgb(8, 20, 39)});
        d.setCornerRadius(dp(radius)); d.setStroke(dp(1), stroke); return d;
    }
    private TextView text(String value, float size, int color, boolean bold) {
        TextView t = new TextView(this); t.setText(value); t.setTextSize(size); t.setTextColor(color);
        if (bold) t.setTypeface(Typeface.DEFAULT, Typeface.BOLD); return t;
    }
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        LinearLayout page = new LinearLayout(this);
        page.setOrientation(LinearLayout.VERTICAL); page.setPadding(dp(22), dp(28), dp(22), dp(24));
        page.setBackground(new GradientDrawable(GradientDrawable.Orientation.TL_BR,
                new int[]{Color.rgb(5,18,40), Color.rgb(10,48,75), Color.rgb(4,10,25)}));
        TextView planet = text("🌍", 76, Color.WHITE, true); planet.setGravity(Gravity.CENTER);
        page.addView(planet, new LinearLayout.LayoutParams(-1, dp(112)));
        TextView title = text("CỜ VUA AI", 27, Color.WHITE, true); title.setGravity(Gravity.CENTER); page.addView(title);
        TextView sub = text("TRỢ LÝ CỜ VUA NỔI · PHIÊN BẢN VŨ TRỤ", 10, Color.rgb(120,220,255), true);
        sub.setGravity(Gravity.CENTER); LinearLayout.LayoutParams sp = new LinearLayout.LayoutParams(-1, -2);
        sp.topMargin = dp(7); page.addView(sub, sp);
        TextView desc = text("Bàn cờ nổi trên màn hình • Kéo thả tự do • Thu nhỏ thành quân cờ • Điều chỉnh độ trong suốt", 14, Color.rgb(215,231,244), false);
        desc.setGravity(Gravity.CENTER); desc.setLineSpacing(dp(4), 1f);
        LinearLayout.LayoutParams dlp = new LinearLayout.LayoutParams(-1, -2); dlp.topMargin = dp(22); page.addView(desc, dlp);
        Button start = new Button(this); start.setText("♟  MỞ BÀN CỜ NỔI"); start.setAllCaps(false);
        start.setTextSize(16); start.setTextColor(Color.WHITE); start.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        start.setBackground(shape(Color.rgb(16,130,126), Color.rgb(93,225,226), 15));
        LinearLayout.LayoutParams bp = new LinearLayout.LayoutParams(-1, dp(56)); bp.topMargin = dp(28); page.addView(start, bp);
        start.setOnClickListener(v -> startOverlayOrRequestPermission());
        TextView features = text("TÍNH NĂNG HIỆN CÓ\n✓ Bàn cờ và mũi tên gợi ý nước đi\n✓ Chọn quân Trắng / Đen\n✓ Thu nhỏ thành nút ♟ và kéo đến vị trí tùy ý\n✓ Chỉnh độ mờ cửa sổ nổi\n\nCÔNG CỤ MỚI\n✓ 3 phương án nước đi và mũi tên màu\n✓ Tự lưu và khôi phục ván cờ\n✓ Nhập FEN / PGN và sao chép PGN", 14, Color.rgb(218,231,244), false);
        features.setLineSpacing(dp(6), 1f); features.setPadding(dp(16),dp(16),dp(16),dp(16));
        features.setBackground(shape(Color.rgb(18,43,65), Color.rgb(52,122,157), 16));
        LinearLayout.LayoutParams fp = new LinearLayout.LayoutParams(-1, -2); fp.topMargin = dp(20); page.addView(features, fp);
        TextView hint = text("Lần đầu sử dụng: cấp quyền “Hiển thị trên ứng dụng khác” khi Android yêu cầu.", 12, Color.rgb(158,190,211), false);
        hint.setGravity(Gravity.CENTER); LinearLayout.LayoutParams hp = new LinearLayout.LayoutParams(-1,-2);
        hp.topMargin = dp(18); page.addView(hint, hp); setContentView(page);
    }
    private void startOverlayOrRequestPermission() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M && !Settings.canDrawOverlays(this)) {
            Intent i = new Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:" + getPackageName()));
            startActivityForResult(i, REQUEST_OVERLAY);
            Toast.makeText(this, "Hãy bật quyền hiển thị trên ứng dụng khác", Toast.LENGTH_LONG).show(); return;
        }
        Intent service = new Intent(this, FloatingChessService.class);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) startForegroundService(service); else startService(service);
        Toast.makeText(this, "Đã mở bàn cờ nổi", Toast.LENGTH_SHORT).show(); finish();
    }
    @Override protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == REQUEST_OVERLAY) {
            if (Build.VERSION.SDK_INT < Build.VERSION_CODES.M || Settings.canDrawOverlays(this)) startOverlayOrRequestPermission();
            else Toast.makeText(this, "Bạn chưa cấp quyền cửa sổ nổi", Toast.LENGTH_LONG).show();
        }
    }
}
