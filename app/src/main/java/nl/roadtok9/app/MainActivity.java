package nl.roadtok9.app;

import android.app.Activity;
import android.content.Intent;
import android.content.ClipData;
import android.provider.MediaStore;
import android.webkit.ValueCallback;
import androidx.core.content.FileProvider;
import java.io.File;
import java.util.ArrayList;
import android.os.Bundle;
import android.graphics.Color;
import android.net.Uri;
import android.view.WindowInsets;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.widget.FrameLayout;
import androidx.webkit.WebViewAssetLoader;
import androidx.webkit.WebViewClientCompat;
import java.io.ByteArrayInputStream;
import java.nio.charset.StandardCharsets;

public class MainActivity extends Activity {
    private WebView web;
    private ValueCallback<Uri[]> fileCallback;
    private Uri captureUri;
    private static final int PICK_MEDIA = 4321;
    private void chooseFile(ValueCallback<Uri[]> callback, WebChromeClient.FileChooserParams params) {
        if(fileCallback!=null) fileCallback.onReceiveValue(null);
        fileCallback=callback; captureUri=null;
        String[] types=String.join(",",params.getAcceptTypes()).split(",");
        for(int i=0;i<types.length;i++) types[i]=types[i].trim();
        String mime=types.length==1 && !types[0].isEmpty()?types[0]:"*/*";
        try {
            Intent intent;
            if(params.isCaptureEnabled() && (mime.startsWith("image/")||mime.startsWith("video/"))) {
                boolean video=mime.startsWith("video/");
                intent=new Intent(video?MediaStore.ACTION_VIDEO_CAPTURE:MediaStore.ACTION_IMAGE_CAPTURE);
                File dir=new File(getCacheDir(),"capture"); dir.mkdirs();
                File file=File.createTempFile("k9-",video?".mp4":".jpg",dir);
                captureUri=FileProvider.getUriForFile(this,getPackageName()+".files",file);
                intent.putExtra(MediaStore.EXTRA_OUTPUT,captureUri);
                intent.setClipData(ClipData.newRawUri("K9 capture",captureUri));
                intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION|Intent.FLAG_GRANT_WRITE_URI_PERMISSION);
                if(video) intent.putExtra(MediaStore.EXTRA_VIDEO_QUALITY,1);
            } else {
                intent=new Intent(Intent.ACTION_OPEN_DOCUMENT); intent.addCategory(Intent.CATEGORY_OPENABLE);
                intent.setType(mime);
                if(types.length>1) intent.putExtra(Intent.EXTRA_MIME_TYPES,types);
                intent.putExtra(Intent.EXTRA_ALLOW_MULTIPLE,params.getMode()==WebChromeClient.FileChooserParams.MODE_OPEN_MULTIPLE);
            }
            startActivityForResult(intent,PICK_MEDIA);
        } catch(Exception e) { captureUri=null; fileCallback.onReceiveValue(null); fileCallback=null; android.widget.Toast.makeText(this,"Camera of bestandskiezer niet beschikbaar.",android.widget.Toast.LENGTH_LONG).show(); }
    }
    @Override protected void onActivityResult(int requestCode,int resultCode,Intent data) {
        super.onActivityResult(requestCode,resultCode,data);
        if(requestCode!=PICK_MEDIA || fileCallback==null) return;
        Uri[] result=null;
        if(resultCode==RESULT_OK) {
            if(data!=null && data.getClipData()!=null) {
                ArrayList<Uri> uris=new ArrayList<>();
                for(int i=0;i<data.getClipData().getItemCount();i++) uris.add(data.getClipData().getItemAt(i).getUri());
                result=uris.toArray(new Uri[0]);
            } else if(data!=null && data.getData()!=null) result=new Uri[]{data.getData()};
            else if(captureUri!=null) result=new Uri[]{captureUri};
        }
        if(result!=null) {
            ArrayList<Uri> safe=new ArrayList<>();
            for(Uri uri:result) if(uri!=null && "content".equals(uri.getScheme())) safe.add(uri);
            result=safe.isEmpty()?null:safe.toArray(new Uri[0]);
        }
        fileCallback.onReceiveValue(result); fileCallback=null; captureUri=null;
    }
    private static final String HOST = "appassets.androidplatform.net";
    private static final String START = "https://" + HOST + "/assets/www/index.html";
    private boolean local(Uri u) { return "https".equals(u.getScheme()) && HOST.equals(u.getHost()) && u.getPath()!=null && u.getPath().startsWith("/assets/www/"); }
    private WebResourceResponse blocked() { return new WebResourceResponse("text/plain", "UTF-8", 404, "Not Found", java.util.Collections.emptyMap(), new ByteArrayInputStream("Not available".getBytes(StandardCharsets.UTF_8))); }
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        FrameLayout root = new FrameLayout(this);
        root.setBackgroundColor(Color.rgb(21,26,23));
        root.setOnApplyWindowInsetsListener((v,insets)-> {
            if(android.os.Build.VERSION.SDK_INT>=30) {
                android.graphics.Insets a=insets.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout()|WindowInsets.Type.ime());
                v.setPadding(a.left,a.top,a.right,a.bottom);
            } else v.setPadding(insets.getSystemWindowInsetLeft(),insets.getSystemWindowInsetTop(),insets.getSystemWindowInsetRight(),insets.getSystemWindowInsetBottom());
            return WindowInsets.CONSUMED;
        });
        web = new WebView(this); web.setBackgroundColor(Color.rgb(21,26,23));
        root.addView(web,new FrameLayout.LayoutParams(-1,-1)); setContentView(root); root.requestApplyInsets();
        WebSettings settings=web.getSettings();
        settings.setJavaScriptEnabled(true); settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false); settings.setAllowContentAccess(true);
        settings.setAllowFileAccessFromFileURLs(false); settings.setAllowUniversalAccessFromFileURLs(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setUserAgentString(settings.getUserAgentString()+" RoadToK9Android/1");
        WebViewAssetLoader loader=new WebViewAssetLoader.Builder().addPathHandler("/assets/",new WebViewAssetLoader.AssetsPathHandler(this)).build();
        web.setWebViewClient(new WebViewClientCompat(){
            @Override public WebResourceResponse shouldInterceptRequest(WebView view,WebResourceRequest request){
                if(!local(request.getUrl())) return blocked();
                WebResourceResponse response=loader.shouldInterceptRequest(request.getUrl());
                return response!=null?response:blocked();
            }
            @Override public boolean shouldOverrideUrlLoading(WebView view,WebResourceRequest request){return !local(request.getUrl());}
        });
        web.setWebChromeClient(new WebChromeClient(){
            @Override public boolean onShowFileChooser(WebView view,ValueCallback<Uri[]> callback,FileChooserParams params){chooseFile(callback,params);return true;}
        });
        web.loadUrl(START);
    }
    @Override public void onBackPressed(){ if(web!=null) web.evaluateJavascript("window.k9Back ? window.k9Back() : false",value->{if(!"true".equals(value))finish();}); else super.onBackPressed(); }
    @Override protected void onDestroy(){ if(web!=null){web.destroy();web=null;}super.onDestroy(); }
}
