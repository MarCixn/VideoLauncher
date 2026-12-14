package com.marcixn.videolauncher;

import android.app.Activity;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.MotionEvent;
import android.view.ScaleGestureDetector;
import android.view.View;
import android.view.WindowManager;
import android.widget.FrameLayout;
import android.widget.ImageView;

import org.json.JSONObject;

import java.io.BufferedInputStream;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.net.DatagramPacket;
import java.net.DatagramSocket;
import java.net.HttpURLConnection;
import java.net.InetAddress;
import java.net.URL;

/**
 * Fullscreen activity for displaying PC screen stream via ImageView.
 * Uses manual MJPEG parsing for better stability than WebView.
 */
public class ScreenStreamActivity extends Activity {

    private ImageView imageView;
    private FrameLayout container;
    private String streamUrl;
    private String pcIp;
    private int monitor = 3;
    private static final int CONTROL_PORT = 5558;
    private Handler handler = new Handler(Looper.getMainLooper());

    private float lastTouchX = 0;
    private float lastTouchY = 0;

    // Pinch-to-zoom
    private ScaleGestureDetector scaleDetector;
    private float scaleFactor = 1.0f;
    private float minScale = 1.0f;
    private float maxScale = 5.0f;
    private float translateX = 0f;
    private float translateY = 0f;
    private float lastPanX = 0f;
    private float lastPanY = 0f;
    private boolean isPanning = false;
    private int activePointerId = -1;
    private long lastDoubleTapTime = 0;
    private static final long DOUBLE_TAP_TIMEOUT = 300;

    // Stream thread
    private Thread streamThread;
    private volatile boolean running = false;
    private Bitmap currentBitmap = null; // For recycling

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        // Fullscreen
        getWindow().setFlags(
            WindowManager.LayoutParams.FLAG_FULLSCREEN,
            WindowManager.LayoutParams.FLAG_FULLSCREEN
        );
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        getWindow().getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_HIDE_NAVIGATION |
            View.SYSTEM_UI_FLAG_FULLSCREEN |
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
        );

        // Get stream URL from intent
        streamUrl = getIntent().getStringExtra("stream_url");
        if (streamUrl == null) {
            finish();
            return;
        }

        // Extract PC IP from stream URL
        try {
            String urlPart = streamUrl.replace("http://", "");
            pcIp = urlPart.split(":")[0];
        } catch (Exception e) {
            pcIp = "192.168.0.189";
        }

        monitor = getIntent().getIntExtra("monitor", 3);

        // Create container
        container = new FrameLayout(this);
        container.setBackgroundColor(0xFF000000);

        // Create ImageView instead of WebView
        imageView = new ImageView(this);
        imageView.setBackgroundColor(0xFF000000);
        imageView.setScaleType(ImageView.ScaleType.FIT_CENTER);

        container.addView(imageView, new FrameLayout.LayoutParams(
            FrameLayout.LayoutParams.MATCH_PARENT,
            FrameLayout.LayoutParams.MATCH_PARENT));
        setContentView(container);

        // Initialize pinch-to-zoom
        scaleDetector = new ScaleGestureDetector(this, new ScaleListener());

        // Start stream
        startStream();
    }

    private void startStream() {
        running = true;
        streamThread = new Thread(() -> {
            while (running) {
                try {
                    connectAndStream();
                } catch (Exception e) {
                    // Connection failed, retry after delay
                    try { Thread.sleep(2000); } catch (InterruptedException ie) { break; }
                }
            }
        });
        streamThread.start();
    }

    private void connectAndStream() throws Exception {
        URL url = new URL(streamUrl);
        HttpURLConnection conn = (HttpURLConnection) url.openConnection();
        conn.setConnectTimeout(15000);
        conn.setReadTimeout(30000);
        conn.setRequestProperty("Connection", "keep-alive");

        InputStream is = new BufferedInputStream(conn.getInputStream(), 65536);
        ByteArrayOutputStream buffer = new ByteArrayOutputStream(65536);

        byte[] chunk = new byte[8192];
        byte prevByte = 0;
        boolean inImage = false;

        while (running) {
            int read = is.read(chunk);
            if (read == -1) break;

            for (int i = 0; i < read; i++) {
                byte b = chunk[i];

                // Look for JPEG markers (FF followed by marker type)
                if (prevByte == (byte)0xFF) {
                    if (b == (byte)0xD8) {
                        // JPEG start - reset buffer and start collecting
                        buffer.reset();
                        buffer.write(0xFF);
                        buffer.write(0xD8);
                        inImage = true;
                    } else if (b == (byte)0xD9 && inImage) {
                        // JPEG end - we have a complete frame
                        buffer.write(b);
                        final byte[] jpegData = buffer.toByteArray();
                        buffer.reset();
                        inImage = false;

                        // Display frame
                        handler.post(() -> {
                            try {
                                Bitmap newBmp = BitmapFactory.decodeByteArray(jpegData, 0, jpegData.length);
                                if (newBmp != null && imageView != null) {
                                    Bitmap oldBmp = currentBitmap;
                                    currentBitmap = newBmp;
                                    imageView.setImageBitmap(newBmp);
                                    if (oldBmp != null && !oldBmp.isRecycled()) {
                                        oldBmp.recycle();
                                    }
                                }
                            } catch (Exception e) {}
                        });
                    } else if (inImage) {
                        buffer.write(b);
                    }
                } else if (inImage) {
                    buffer.write(b);
                }

                prevByte = b;
            }
        }

        is.close();
        conn.disconnect();
    }

    private void stopStream() {
        running = false;
        if (streamThread != null) {
            streamThread.interrupt();
            streamThread = null;
        }
    }

    private class ScaleListener extends ScaleGestureDetector.SimpleOnScaleGestureListener {
        @Override
        public boolean onScale(ScaleGestureDetector detector) {
            float prevScale = scaleFactor;
            scaleFactor *= detector.getScaleFactor();
            scaleFactor = Math.max(minScale, Math.min(scaleFactor, maxScale));

            float focusX = detector.getFocusX();
            float focusY = detector.getFocusY();
            float scaleChange = scaleFactor / prevScale;

            translateX = focusX - scaleChange * (focusX - translateX);
            translateY = focusY - scaleChange * (focusY - translateY);

            constrainTranslation();
            applyTransform();
            return true;
        }
    }

    private void constrainTranslation() {
        if (imageView == null) return;
        float maxTransX = (scaleFactor - 1) * imageView.getWidth() / 2;
        float maxTransY = (scaleFactor - 1) * imageView.getHeight() / 2;
        translateX = Math.max(-maxTransX, Math.min(maxTransX, translateX));
        translateY = Math.max(-maxTransY, Math.min(maxTransY, translateY));
    }

    private void applyTransform() {
        if (imageView == null) return;
        imageView.setScaleX(scaleFactor);
        imageView.setScaleY(scaleFactor);
        imageView.setTranslationX(translateX);
        imageView.setTranslationY(translateY);
    }

    @Override
    protected void onResume() {
        super.onResume();
        getWindow().getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_HIDE_NAVIGATION |
            View.SYSTEM_UI_FLAG_FULLSCREEN |
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
        );
        if (!running) {
            startStream();
        }
    }

    @Override
    protected void onPause() {
        super.onPause();
    }

    @Override
    protected void onDestroy() {
        super.onDestroy();
        stopStream();
        imageView = null;
    }

    @Override
    public void onBackPressed() {
        stopStream();
        finish();
    }

    @Override
    public boolean dispatchTouchEvent(MotionEvent event) {
        scaleDetector.onTouchEvent(event);

        int action = event.getActionMasked();
        int pointerCount = event.getPointerCount();

        switch (action) {
            case MotionEvent.ACTION_DOWN:
                lastTouchX = event.getX();
                lastTouchY = event.getY();
                lastPanX = event.getX();
                lastPanY = event.getY();
                activePointerId = event.getPointerId(0);
                isPanning = false;
                break;

            case MotionEvent.ACTION_MOVE:
                if (pointerCount == 1 && scaleFactor > 1.0f && !scaleDetector.isInProgress()) {
                    int pointerIndex = event.findPointerIndex(activePointerId);
                    if (pointerIndex >= 0) {
                        float x = event.getX(pointerIndex);
                        float y = event.getY(pointerIndex);
                        float dx = x - lastPanX;
                        float dy = y - lastPanY;

                        if (Math.abs(dx) > 5 || Math.abs(dy) > 5) {
                            isPanning = true;
                        }

                        if (isPanning) {
                            translateX += dx;
                            translateY += dy;
                            constrainTranslation();
                            applyTransform();
                        }

                        lastPanX = x;
                        lastPanY = y;
                    }
                } else if (pointerCount > 1) {
                    isPanning = true;
                }
                break;

            case MotionEvent.ACTION_UP:
                if (!isPanning && !scaleDetector.isInProgress() && imageView != null) {
                    float dx = Math.abs(event.getX() - lastTouchX);
                    float dy = Math.abs(event.getY() - lastTouchY);

                    if (dx < 30 && dy < 30) {
                        long now = System.currentTimeMillis();

                        if (now - lastDoubleTapTime < DOUBLE_TAP_TIMEOUT) {
                            resetZoom();
                            lastDoubleTapTime = 0;
                        } else {
                            lastDoubleTapTime = now;

                            float touchX = event.getX();
                            float touchY = event.getY();
                            float centerX = imageView.getWidth() / 2f;
                            float centerY = imageView.getHeight() / 2f;
                            float contentX = (touchX - centerX - translateX) / scaleFactor + centerX;
                            float contentY = (touchY - centerY - translateY) / scaleFactor + centerY;
                            float relX = Math.max(0f, Math.min(1f, contentX / imageView.getWidth()));
                            float relY = Math.max(0f, Math.min(1f, contentY / imageView.getHeight()));

                            sendClickToPC(relX, relY);
                        }
                    }
                }
                activePointerId = -1;
                isPanning = false;
                break;

            case MotionEvent.ACTION_CANCEL:
                activePointerId = -1;
                isPanning = false;
                break;

            case MotionEvent.ACTION_POINTER_UP:
                int pointerIndex = event.getActionIndex();
                int pointerId = event.getPointerId(pointerIndex);
                if (pointerId == activePointerId) {
                    int newPointerIndex = pointerIndex == 0 ? 1 : 0;
                    if (newPointerIndex < event.getPointerCount()) {
                        lastPanX = event.getX(newPointerIndex);
                        lastPanY = event.getY(newPointerIndex);
                        activePointerId = event.getPointerId(newPointerIndex);
                    }
                }
                break;
        }

        return true;
    }

    private void resetZoom() {
        scaleFactor = 1.0f;
        translateX = 0f;
        translateY = 0f;
        applyTransform();
    }

    private void sendClickToPC(final float relX, final float relY) {
        new Thread(() -> {
            try {
                JSONObject cmd = new JSONObject();
                cmd.put("action", "click");
                cmd.put("x", relX);
                cmd.put("y", relY);
                cmd.put("monitor", monitor);

                byte[] data = cmd.toString().getBytes();
                DatagramSocket socket = new DatagramSocket();
                socket.setSoTimeout(500);
                InetAddress address = InetAddress.getByName(pcIp);
                DatagramPacket packet = new DatagramPacket(data, data.length, address, CONTROL_PORT);
                socket.send(packet);
                socket.close();
            } catch (Exception e) {
                e.printStackTrace();
            }
        }).start();
    }
}
