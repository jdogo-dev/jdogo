import com.jdogo.ai.*; import com.jdogo.core.doc.DocCodec;
import com.knuddels.jtokkit.Encodings; import com.knuddels.jtokkit.api.*; import java.nio.file.*; import java.util.*; import java.util.function.*; import java.math.BigDecimal;
public class Bench {
  static final tools.jackson.databind.ObjectMapper JM = new tools.jackson.databind.json.JsonMapper();
  static boolean eq(Object a, Object b){
    if (a instanceof Number x && b instanceof Number y) return new BigDecimal(x.toString()).compareTo(new BigDecimal(y.toString()))==0;
    if (a instanceof Map<?,?> m && b instanceof Map<?,?> n){ if(m.size()!=n.size())return false; for(var e:m.entrySet()){ if(!n.containsKey(e.getKey())||!eq(e.getValue(),n.get(e.getKey())))return false;} return true;}
    if (a instanceof List<?> l && b instanceof List<?> k){ if(l.size()!=k.size())return false; for(int i=0;i<l.size();i++) if(!eq(l.get(i),k.get(i)))return false; return true;}
    return Objects.equals(a,b);
  }
  static volatile Object sink;
  /** Median ns per op over 11 batches of ~40 ms, after ~600 ms warmup. */
  static double time(Supplier<Object> op){
    long end=System.nanoTime()+600_000_000L; long n=0; while(System.nanoTime()<end){ sink=op.get(); n++; }
    long per=Math.max(1,n*40/600); double[] b=new double[11];
    for(int k=0;k<11;k++){ long s=System.nanoTime(); for(long i=0;i<per;i++) sink=op.get(); b[k]=(System.nanoTime()-s)/(double)per; }
    Arrays.sort(b); return b[5];
  }
  static String instr(String payload){
    try { return (String) JDogoAI.class.getMethod("instructionFor", String.class).invoke(null, payload); } catch(Exception e){ return ""; }
  }
  public static void main(String[] a) throws Exception {
    Encoding o=Encodings.newDefaultEncodingRegistry().getEncoding(EncodingType.O200K_BASE);
    StringBuilder out=new StringBuilder("ds\tformat\trows\tjson_bytes\tpayload_bytes\tpayload_tok\tinstr_tok\troundtrip\tenc_us\tdec_us\n");
    try (var st=Files.list(Path.of(a[0]))) { for (Path p: st.sorted().filter(x->x.toString().endsWith(".json")).toList()) {
      String ds=p.getFileName().toString().replace(".json",""); String[] qs=Files.readString(p.resolveSibling(ds+".q")).split("\n",2);
      String js=Files.readString(p); Object data=JM.readValue(js,Object.class); int rows=data instanceof List<?> l? l.size():1;
      String q=qs[0];
      var opt=OptimizationOptions.builder().model("openai/gpt-4o-mini");
      try { opt.getClass().getMethod("question",String.class).invoke(opt,q); } catch(NoSuchMethodException e) {}
      OptimizationOptions oo=opt.build();
      Map<String,Supplier<Object>> enc=new LinkedHashMap<>();
      enc.put("JSON",()->JM.writeValueAsString(data));
      enc.put("JDOGO_STANDARD",()->DocCodec.encodeStandard(data));
      enc.put("JDOGO_LEGIBLE",()->DocCodec.encodeLegible(data));
      enc.put("JDOGO_LEGIBLE_KEYS",()->DocCodec.encodeLegibleKeys(data));
      enc.put("JDOGO_AUTO",()->JDogoAI.optimize(data,oo));
      for (var e: enc.entrySet()) {
        Object r=e.getValue().get();
        String payload = r instanceof OptimizationResult or ? or.rawPayload() : (String) r;
        String ins = r instanceof OptimizationResult or ? (or.instruction()==null?"":or.instruction()) : e.getKey().equals("JSON")?"":instr(payload);
        boolean isJson = payload.startsWith("[")||payload.startsWith("{");
        Supplier<Object> dec = isJson && !payload.startsWith("@") && e.getKey().equals("JSON") ? ()->JM.readValue(payload,Object.class) : ()->DocCodec.decode(payload);
        String rt; try { rt = eq(data,dec.get())?"ok":"MISMATCH"; } catch(Exception ex){ rt="ERROR"; }
        double te=time(e.getValue()), td=time(dec);
        out.append(String.join("\t",ds,e.getKey(),""+rows,""+js.getBytes().length,""+payload.getBytes().length,""+o.countTokens(payload),""+(ins.isEmpty()?0:o.countTokens(ins)),rt,String.format("%.1f",te/1000),String.format("%.1f",td/1000))).append('\n');
        System.err.println(ds+" "+e.getKey()+" done");
      }
    }}
    Files.writeString(Path.of(a[1]), out);
  }
}
