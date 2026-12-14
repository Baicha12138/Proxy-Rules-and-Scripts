# 海外 AI 平台分流（Quantumult X）

[规则文件](AI-Overseas.list) · [Raw 订阅](https://raw.githubusercontent.com/Baicha12138/Proxy-Rules-and-Scripts/main/Rules/AI-Overseas.list) · [第三方许可](AI-Overseas.NOTICES.txt)

覆盖 Claude、ChatGPT / OpenAI API、Gemini / NotebookLM、Microsoft / GitHub Copilot、Grok、Perplexity、Cursor、Windsurf、Mistral、Hugging Face、Midjourney、ElevenLabs 等。前半部分为人工维护规则，文件末尾为自动同步规则。

## 导入

把下面这行加到**已有的** `[filter_remote]` 段下（已有该段时不用再写一次段名）：

```ini
https://raw.githubusercontent.com/Baicha12138/Proxy-Rules-and-Scripts/main/Rules/AI-Overseas.list, tag=Overseas AI, enabled=true
```

默认走 Quantumult X 的 `proxy` 策略。如果你已经有名为 `AI` 的策略组，使用下面一行替换上面那行，不要同时订阅两次：

```ini
https://raw.githubusercontent.com/Baicha12138/Proxy-Rules-and-Scripts/main/Rules/AI-Overseas.list, tag=Overseas AI, force-policy=AI, enabled=true
```

只需导入分流资源，不需要 MITM、重写或脚本。导入后，可在 Quantumult X 请求记录里查看 `api.anthropic.com` 或 `claude.ai` 是否命中预期策略；如果命中其他规则，先检查配置中的同域或宽泛分流规则。

## Claude / Anthropic

**29 条启用规则：24 条域名匹配 + 2 条域名关键词 + 3 条官方入站 IP 规则。** 以 [v2fly 的 Anthropic 专表](https://github.com/v2fly/domain-list-community/blob/de0da556efcedcde5a4f8e8499207418de689981/data/anthropic)为底表，纳入全部 19 条非遥测规则。上游两条精确遥测主机作为注释保留，现由关键词覆盖。

- **核心与官网**：覆盖 `anthropic.com`、`claude.ai`、`claude.com`、`claude.app`、`claudeusercontent.com`、`claudemcpcontent.com` 及其子域，涵盖网页、Desktop、Claude Code、API、Console、升级下载、附件、预览和 Anthropic 托管的 MCP 内容。官网 CDN 仅匹配专用主机 `servd-anthropic-website.b-cdn.net`。
- **社区补充**：`ant.dev`、`anthropic.team`、`antspace.dev`、`chatbotclaude.com`、`claude.new`、`claude.site`、`claudemcpclient.com`、`claudepages.dev`、`claudestudio.com` 来自 [v2fly 收录记录](https://github.com/v2fly/domain-list-community/pull/4116)，不是官方必需域名清单。
- **公网云入口和 IP**：加入 Google Cloud 上的 Anthropic 托管主机 `claude.googleapis.com`、Claude Platform on AWS 的区域主机 `aws-external-anthropic.*.api.aws`，以及官方发布的两个 IPv4、一个 IPv6 入站网段。未加入 Anthropic 回连用户服务所用的出站网段，也不匹配整个 `googleapis.com` 或 `api.aws`。使用 PrivateLink 或企业私有路由时，应按自己的网络配置处理。
- **共享依赖**：Claude 登录可能用到 `hcaptcha.com` 和 `challenges.cloudflare.com`，旧安装器及部分插件元数据可能用到 `storage.googleapis.com`。这些是跨站共享主机，默认继续走原有规则，或按需启用下方的补充订阅。自定义 SSO、MCP 和云模型网关依赖也应按实际部署单独配置。

### VPSDance 扩展（可选）

[VPSDance 原版 Quantumult X 规则](https://github.com/VPSDance/ai-proxy-rules/blob/c7c47990a86e4ef127686017b7221d04a47b9a1b/rules/quantumult-x/anthropic.list)在这个版本有 47 条。主合集增加了 3 个 Claude 专用的 Auth0、Cloudflare CDN 和 Ghost 主机，全部精确匹配。

[可选依赖规则（20 条）](Claude-Dependencies.list)单独处理 MCP 文档、登录验证、旧安装器/插件依赖、客服、功能开关及遥测。也收录了 VPSDance 补充的 6 个 DNS 观察主机，仅精确匹配，不把它们当成 Claude 必需地址。该补充文件仍需单独导入。它里面的 Sentry 和 Datadog 主机现在也已被主合集的关键词覆盖。需要时在 `[filter_remote]` 添加这一行；如果主合集使用 `force-policy=AI`，这里也加上同一个策略：

```ini
https://raw.githubusercontent.com/Baicha12138/Proxy-Rules-and-Scripts/main/Rules/Claude-Dependencies.list, tag=Claude Dependencies, enabled=true
```

主合集启用了 `sentry` 和 `datadog` 两条 `host-keyword`：任何域名包含它们都会命中，不限于 Claude。`sift`、整个 ASN 和范围更宽的 IP 段未采用。保留 Anthropic 官方公布的客户端入站段；`anthropic.com.cn` 和 `modelcontextprotocol.com` 未确认是当前 Claude 服务所需入口，也不导入。

## 收录边界

- 按服务归属筛选，排除中国大陆平台及其海外品牌或国际入口，不以 `.cn` 后缀作为判断依据。
- `host` 精确匹配主机，`host-suffix` 用于专用域名及其子域；不收录 `google.com`、`googleapis.com`、`github.com`、`amazonaws.com`、`webpubsub.azure.com` 等通用后缀。Copilot 登录、AI Studio 的 Google 登录等共享入口继续走原有规则。
- 主要按域名分流，只有 Claude 额外加入官方入站 IP 网段；不含 ASN 或兜底规则。未列出的纯 IP 流量（例如部分语音连接）仍走原有规则。已停用的 Sora 网页和应用未单独加入。
- 校验过规则格式、重复及子域覆盖；未在设备上实测服务连通性。

## 自动同步上游

[GitHub Actions](https://github.com/Baicha12138/Proxy-Rules-and-Scripts/actions/workflows/sync-ai-rules.yml) 每 6 小时检查一次上游（UTC 00:17、06:17、12:17、18:17；也可点 **Run workflow** 手动检查）。它读取 [VPSDance 海外版](https://github.com/VPSDance/ai-proxy-rules/blob/main/rules/quantumult-x/global.list)、[v2fly Anthropic](https://github.com/v2fly/domain-list-community/blob/master/data/anthropic) 和 [storevip AI](https://github.com/storevip/Quantumult-X-Rules/blob/main/AI.list)，只在符合条件的规则发生增删时提交。

- 脚本只重建 `AI-Overseas.list` 末尾 `BEGIN GENERATED UPSTREAM RULES` 和 `END GENERATED UPSTREAM RULES` 之间的内容。手工规则、Claude 官方 IP、Sentry / Datadog 关键词、可选依赖订阅和 B 站配置不会被覆盖。
- 自动收录限定在审核过的海外服务和专用域名范围，不照搬上游的关键词、整站共享后缀、IP 或 ASN。新平台和未归类的共享依赖需要人工加入。更新失败、上游响应不完整或生成规则增删异常时，保留上一次已发布的订阅；详情见 Actions 日志。
- 维护入口：[同步脚本](../Scripts/sync_ai_rules.py)。在仓库根目录运行 `python3 Scripts/sync_ai_rules.py --preview` 可预览，不会修改文件。

## 参考与许可

- GitHub 上游（按固定版本筛选、重组）：[VPSDance Anthropic（Quantumult X）](https://github.com/VPSDance/ai-proxy-rules/blob/c7c47990a86e4ef127686017b7221d04a47b9a1b/rules/quantumult-x/anthropic.list)；[storevip / Quantumult-X-Rules · AI.list](https://github.com/storevip/Quantumult-X-Rules/blob/06b4d61f19656ce7914ae0449f6eea092de6b640/AI.list)；[v2fly / domain-list-community · AI 分类](https://github.com/v2fly/domain-list-community/blob/42cf8699ba3342a69e460748a531ebb24560effa/data/category-ai-!cn)、[Anthropic](https://github.com/v2fly/domain-list-community/blob/de0da556efcedcde5a4f8e8499207418de689981/data/anthropic)、[Google AI](https://github.com/v2fly/domain-list-community/blob/42cf8699ba3342a69e460748a531ebb24560effa/data/google-deepmind)、[GitHub Copilot](https://github.com/v2fly/domain-list-community/blob/42cf8699ba3342a69e460748a531ebb24560effa/data/github-copilot)、[Cursor](https://github.com/v2fly/domain-list-community/blob/42cf8699ba3342a69e460748a531ebb24560effa/data/cursor)、[Perplexity](https://github.com/v2fly/domain-list-community/blob/42cf8699ba3342a69e460748a531ebb24560effa/data/perplexity) 等。上游分类是线索，不是本合集的收录标准。
- 官方交叉核对：[Claude Desktop 网络要求](https://code.claude.com/docs/en/desktop#network-access-requirements)、[Claude Code 网络要求](https://code.claude.com/docs/en/network-config#network-access-requirements)、[Claude 官方入站 IP 和 AWS 端点](https://platform.claude.com/docs/en/api/ip-addresses#inbound-ip-addresses)、[Google Cloud 上的 Anthropic 托管 Claude](https://docs.cloud.google.com/gemini/platform/models/partner-models/claude/anthropic-managed)、[ChatGPT 网络要求](https://help.openai.com/en/articles/9247338-network-recommendations-for-chatgpt-errors-on-web-and-apps)、[Gemini API](https://ai.google.dev/api)、[GitHub Copilot 网络要求](https://docs.github.com/en/copilot/reference/copilot-allowlist-reference)、[Amazon Q Developer 网络要求](https://docs.aws.amazon.com/amazonq/latest/qdeveloper-ug/firewall.html)、[Sora 停用说明](https://help.openai.com/en/articles/20001152-what-to-know-about-the-sora-discontinuation)。
- 分流语法以 [Quantumult X 官方示例](https://github.com/crossutility/Quantumult-X/blob/093faf010a40c275f33b5b10d4ab6375c54efbbb/sample.conf)为准。上游 MIT 版权和许可文本见 [AI-Overseas.NOTICES.txt](AI-Overseas.NOTICES.txt)。
