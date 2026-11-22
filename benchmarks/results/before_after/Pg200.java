package com.jdogo.playground;
import com.jdogo.playground.*; import com.jdogo.ai.*; import com.jdogo.core.doc.DocCodec;
import java.nio.file.*; import java.util.*;
public class Pg200 {
  public static void main(String[] a) throws Exception {
    var M=new com.fasterxml.jackson.databind.ObjectMapper();
    ComparisonService svc=new ComparisonService();
    StringBuilder out=new StringBuilder("id\tgroup\tformat\tpass\tbytes\ttok_o200k\tinstr_tok\tenc_us\tdec_us\terror\n");
    var opt=OptimizationOptions.builder().model("openai/gpt-4o-mini").build();
    for (ComparisonCases.Case c: ComparisonCases.all()) {
      String json=ComparisonCases.toJson(c.data().get());
      var res=svc.run(c.id(),c.group(),c.title(),c.description(),json,false);
      for (var f: res.formats) {
        boolean ok=f.encodeOk&&f.decodeOk&&f.lossless;
        out.append(String.join("\t",c.id(),c.group(),f.id,ok?"1":"0",""+f.bytes,""+f.tokensO200k,"0",String.format("%.2f",f.encodeUs),String.format("%.2f",f.decodeUs),f.error==null?"":f.error.replaceAll("[\\t\\n]"," "))).append('\n');
      }
      Object tree=M.readValue(json,Object.class);
      String err=""; boolean ok=false; int tok=0,itok=0,bytes=0; double enc=0,dec=0;
      try {
        OptimizationResult r=null; long[] t=new long[5];
        for(int i=0;i<5;i++){ long s=System.nanoTime(); r=JDogoAI.optimize(tree,opt); t[i]=System.nanoTime()-s; }
        Arrays.sort(t); enc=t[2]/1000.0;
        String p=r.rawPayload(); bytes=p.getBytes("UTF-8").length;
        tok=svc.tokens(p).o200k(); itok=r.instruction()==null||r.instruction().isEmpty()?0:svc.tokens(r.instruction()).o200k();
        Object back=null; long[] d=new long[5];
        for(int i=0;i<5;i++){ long s=System.nanoTime();
          try { back=DocCodec.decode(p); } catch(Exception ex){ back=M.readValue(p,Object.class); }
          d[i]=System.nanoTime()-s; }
        Arrays.sort(d); dec=d[2]/1000.0;
        ok=ComparisonService.semanticEquals(tree,back);
      } catch(Throwable e){ err=String.valueOf(e).replaceAll("[\\t\\n]"," "); }
      out.append(String.join("\t",c.id(),c.group(),"jdogo_auto",ok?"1":"0",""+bytes,""+tok,""+itok,String.format("%.2f",enc),String.format("%.2f",dec),err)).append('\n');
      System.err.print(".");
    }
    Files.writeString(Path.of(a[0]),out);
  }
}
