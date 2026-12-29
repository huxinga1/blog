// 由 hexocf 自动生成：Cloudflare Workers 入口（通过 ASSETS 绑定提供静态资源）
// 有 main 脚本的 Worker 才能绑定自定义域名。
export default {
  async fetch(request, env) {
    return env.ASSETS.fetch(request);
  },
};
