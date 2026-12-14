# 海外 AI 平台分流（Quantumult X）

[规则文件](AI-Overseas.list) · [Raw 订阅](https://raw.githubusercontent.com/Baicha12138/Proxy-Rules-and-Scripts/main/Rules/AI-Overseas.list) · [第三方许可](AI-Overseas.NOTICES.txt)

截至 2026-12-14，共 **206 条域名规则**。覆盖 Claude、ChatGPT / OpenAI API、Gemini / NotebookLM、Microsoft / GitHub Copilot、Grok、Perplexity、Cursor、Windsurf、Mistral、Hugging Face、Midjourney、ElevenLabs 等，按平台和用途分组。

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

- **核心**：`anthropic.com`、`claude.ai`、`claude.com`、`claude.app`、`claudeusercontent.com`、`claudemcpcontent.com` 均按后缀匹配。覆盖官方列出的 Web、Desktop 和 Claude Code 直连端点，包括 API、Console、登录回调、下载、附件、预览和 Anthropic 托管的 MCP 内容。无需为这些后缀下的主机重复加规则。
- **补充**：开发者博客、官方短链和 Academy；网站的专用 CDN 只匹配 `servd-anthropic-website.b-cdn.net`，不匹配整个 `b-cdn.net`；`claude.googleapis.com` 是 Google Cloud 上的 Anthropic 托管端点，单独精确匹配。
- **按需处理**：SSO、第三方登录、hCaptcha、Cloudflare 验证、自定义 MCP、包管理器及遥测由现有配置处理。本合集不默认纳入这些共享域名，也不把 Bedrock、Vertex/Agent Platform 或其他托管环境的整域归到 Claude。使用这些服务时按部署文档和实际主机名补充。

## 收录边界

- 按服务归属筛选，排除中国大陆平台及其海外品牌或国际入口，不以 `.cn` 后缀作为判断依据。
- `host` 精确匹配主机，`host-suffix` 用于专用域名及其子域；不收录 `google.com`、`googleapis.com`、`github.com`、`amazonaws.com`、`webpubsub.azure.com` 等通用后缀。Copilot 登录、AI Studio 的 Google 登录等共享入口继续走原有规则。
- 这是域名分流，不含 IP 段、ASN 或兜底规则；纯 IP 访问（例如部分语音连接）不在覆盖范围内。已停用的 Sora 网页和应用未单独加入。
- 校验过规则格式、重复及子域覆盖；未在设备上实测服务连通性。

## 参考与许可

- GitHub 上游（按固定版本筛选、重组）：[storevip / Quantumult-X-Rules · AI.list](https://github.com/storevip/Quantumult-X-Rules/blob/06b4d61f19656ce7914ae0449f6eea092de6b640/AI.list)；[v2fly / domain-list-community · AI 分类](https://github.com/v2fly/domain-list-community/blob/42cf8699ba3342a69e460748a531ebb24560effa/data/category-ai-!cn)、[Anthropic](https://github.com/v2fly/domain-list-community/blob/42cf8699ba3342a69e460748a531ebb24560effa/data/anthropic)、[Google AI](https://github.com/v2fly/domain-list-community/blob/42cf8699ba3342a69e460748a531ebb24560effa/data/google-deepmind)、[GitHub Copilot](https://github.com/v2fly/domain-list-community/blob/42cf8699ba3342a69e460748a531ebb24560effa/data/github-copilot)、[Cursor](https://github.com/v2fly/domain-list-community/blob/42cf8699ba3342a69e460748a531ebb24560effa/data/cursor)、[Perplexity](https://github.com/v2fly/domain-list-community/blob/42cf8699ba3342a69e460748a531ebb24560effa/data/perplexity) 等。上游分类是线索，不是本合集的收录标准。
- 官方交叉核对：[Claude Desktop 网络要求](https://code.claude.com/docs/en/desktop#network-access-requirements)、[Claude Code 网络要求](https://code.claude.com/docs/en/network-config#network-access-requirements)、[Google Cloud 上的 Anthropic 托管 Claude](https://docs.cloud.google.com/gemini/platform/models/partner-models/claude/anthropic-managed)、[ChatGPT 网络要求](https://help.openai.com/en/articles/9247338-network-recommendations-for-chatgpt-errors-on-web-and-apps)、[Gemini API](https://ai.google.dev/api)、[GitHub Copilot 网络要求](https://docs.github.com/en/copilot/reference/copilot-allowlist-reference)、[Amazon Q Developer 网络要求](https://docs.aws.amazon.com/amazonq/latest/qdeveloper-ug/firewall.html)、[Sora 停用说明](https://help.openai.com/en/articles/20001152-what-to-know-about-the-sora-discontinuation)。
- 分流语法以 [Quantumult X 官方示例](https://github.com/crossutility/Quantumult-X/blob/093faf010a40c275f33b5b10d4ab6375c54efbbb/sample.conf)为准。上游 MIT 版权和许可文本见 [AI-Overseas.NOTICES.txt](AI-Overseas.NOTICES.txt)。
