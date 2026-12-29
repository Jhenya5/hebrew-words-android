package app.ivrit.words;
import android.app.Activity;
import android.os.Bundle;
import android.webkit.*;
import android.speech.tts.*;
import java.util.*;
import org.json.JSONArray;
public class Main extends Activity {
 WebView page;
 TextToSpeech engine;
 final Map<String,Voice> voices=new TreeMap<>();
 public void onCreate(Bundle b){
  super.onCreate(b);
  page=new WebView(this);
  setContentView(page);
  page.setOnApplyWindowInsetsListener((view,insets)->{
   view.setPadding(insets.getSystemWindowInsetLeft(),insets.getSystemWindowInsetTop(),insets.getSystemWindowInsetRight(),insets.getSystemWindowInsetBottom());
   return insets;
  });
  page.getSettings().setJavaScriptEnabled(true);
  page.getSettings().setDomStorageEnabled(true);
  page.getSettings().setAllowFileAccess(false);
  page.setWebViewClient(new WebViewClient(){
   public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){return true;}
  });
  page.addJavascriptInterface(this,"Native");
  page.loadUrl("file:///android_asset/index.html");
  engine=new TextToSpeech(this,status->page.post(()->{
   if(status!=TextToSpeech.SUCCESS||isDestroyed())return;
   Set<Voice> all=engine.getVoices();
   if(all!=null)synchronized(voices){
    for(Voice v:all)if(v.getLocale().getLanguage().matches("he|iw"))voices.put(v.getName(),v);
   }
   page.evaluateJavascript("window.voices && voices()",null);
  }));
 }
 @JavascriptInterface public String names(){synchronized(voices){return new JSONArray(voices.keySet()).toString();}}
 @JavascriptInterface public boolean speak(String name,String s){
  Voice v;
  synchronized(voices){v=voices.get(name);}
  return v!=null && engine.setVoice(v)==0 && engine.speak(s.replace('/',','),0,null,"word")==0;
 }
 protected void onDestroy(){engine.shutdown();page.destroy();super.onDestroy();}
}
