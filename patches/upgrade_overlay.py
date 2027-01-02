import sys
from pathlib import Path

p = Path(sys.argv[1])
s = p.read_text()

def replace_once(old, new, label):
    global s
    if old not in s:
        raise SystemExit("Cannot apply overlay fix: missing " + label)
    s = s.replace(old, new, 1)

replace_once(
'''        Button white = smallButton("Trắng");
        Button black = smallButton("Đen");
        Button shrink = smallButton("—");
        Button close = smallButton("×");
        header.addView(white);
        header.addView(black);
        header.addView(shrink);
        header.addView(close);
        panel.addView(header, new LinearLayout.LayoutParams(-1, dp(40)));
''',
'''        Button white = smallButton("Trắng");
        Button black = smallButton("Đen");
        Button close = smallButton("×");
        header.addView(white);
        header.addView(black);
        header.addView(close);
        panel.addView(header, new LinearLayout.LayoutParams(-1, dp(40)));

        // Dedicated, full-width minimize button: no longer squeezed between
        // the side-selection buttons and the close button.
        Button shrink = new Button(this);
        shrink.setText("▼  THU NHỎ CỬA SỔ");
        shrink.setTextSize(12);
        shrink.setTextColor(Color.WHITE);
        shrink.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        shrink.setAllCaps(false);
        shrink.setMinHeight(dp(42));
        shrink.setMinimumHeight(dp(42));
        shrink.setPadding(dp(12), 0, dp(12), 0);
        shrink.setBackground(rounded(Color.rgb(16, 125, 112), Color.rgb(92, 225, 205), 11));
        shrink.setContentDescription("Thu nhỏ bàn cờ thành nút nổi");
        LinearLayout.LayoutParams shrinkParams = new LinearLayout.LayoutParams(-1, dp(42));
        shrinkParams.topMargin = dp(3);
        shrinkParams.bottomMargin = dp(5);
        panel.addView(shrink, shrinkParams);
''',
"header buttons")

replace_once(
'''        bubble.setVisibility(View.GONE);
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
''',
'''        bubble.setVisibility(View.GONE);
        bubble.setContentDescription("Bàn cờ đã thu nhỏ. Chạm để mở lại, giữ và kéo để di chuyển.");
        bubble.setOnClickListener(v -> expandPanel());
        bubble.setOnTouchListener((v, event) -> {
            if (event.getAction() == MotionEvent.ACTION_DOWN) {
                downRawX = event.getRawX(); downRawY = event.getRawY();
                startX = windowParams.x; startY = windowParams.y;
                return true;
            } else if (event.getAction() == MotionEvent.ACTION_MOVE) {
                moveWindow(event);
                return true;
            } else if (event.getAction() == MotionEvent.ACTION_UP) {
                float dx = Math.abs(event.getRawX() - downRawX);
                float dy = Math.abs(event.getRawY() - downRawY);
                if (dx < dp(8) && dy < dp(8)) v.performClick();
                return true;
            } else if (event.getAction() == MotionEvent.ACTION_CANCEL) {
                return true;
            }
            return true;
        });
''',
"bubble touch handling")

replace_once(
'''    private void collapsePanel() {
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
        int screenWidth = getResources().getDisplayMetrics().widthPixels;
        windowParams.width = Math.min(dp(340), screenWidth - dp(20));
        windowParams.height = dp(512);
        try { windowManager.updateViewLayout(root, windowParams); } catch (Exception ignored) { }
    }
''',
'''    private void collapsePanel() {
        if (collapsed || root == null || windowParams == null) return;
        // Hide the whole panel before resizing the WindowManager surface.
        panel.setVisibility(View.GONE);
        bubble.setText("♟");
        bubble.setVisibility(View.VISIBLE);
        bubble.bringToFront();
        windowParams.width = dp(60);
        windowParams.height = dp(60);
        try {
            windowManager.updateViewLayout(root, windowParams);
            collapsed = true;
        } catch (Exception e) {
            // Keep the full board usable if Android rejects the resize.
            bubble.setVisibility(View.GONE);
            panel.setVisibility(View.VISIBLE);
            collapsed = false;
        }
    }

    private void expandPanel() {
        if (!collapsed || root == null || windowParams == null) return;
        int screenWidth = getResources().getDisplayMetrics().widthPixels;
        panel.setVisibility(View.VISIBLE);
        bubble.setVisibility(View.GONE);
        windowParams.width = Math.min(dp(340), Math.max(dp(220), screenWidth - dp(20)));
        windowParams.height = dp(512);
        try {
            windowManager.updateViewLayout(root, windowParams);
            collapsed = false;
        } catch (Exception e) {
            panel.setVisibility(View.GONE);
            bubble.setVisibility(View.VISIBLE);
            collapsed = true;
        }
    }
''',
"collapse and expand lifecycle")

replace_once(
'''        shrink.setOnClickListener(v -> collapsePanel());
''',
'''        shrink.setOnClickListener(v -> collapsePanel());
''',
"minimize click listener")

p.write_text(s)
print("Overlay minimize fix applied:", p)
