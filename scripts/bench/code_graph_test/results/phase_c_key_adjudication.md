# Key adjudication (drafted key vs blind answer)
- express_res_method_count: key 22 kept. response.js has 22 `res.NAME =` lines; the chained aliases (contentType/type, set/header) are already on separate lines (507/508, 670/671), so the blind 24 double-counted.
- express_shared_npm_packages: key kept (debug, router, proxy-addr, mime-types). `router` is required by lib/application.js:26 and lib/express.js:19; the blind pass missed it.
- javalin_filerenderer_implementers: key FIXED. The class in Commonmark.kt is named JavalinCommonmark (javalin-rendering-commonmark/.../Commonmark.kt:14); the draft key used the file name.
- javalin_plugin_direct_subclasses: key kept, question CLARIFIED. ContextPlugin extends Plugin directly (PluginApi.kt:56-59); the old wording "(not subclasses of ContextPlugin)" let the blind pass drop ContextPlugin itself. New wording says it counts and its subclasses do not.
- gson, flask: 16/16 agree; zod 16/16 agree.
