# AI 招聘评估助手

一个本地运行的 Streamlit 招聘初筛工具，支持上传 PDF / DOCX 简历，结合岗位描述和薪资范围生成候选人排序、匹配分析、面试题和 Markdown / HTML 报告。

## 功能

- 支持多份 PDF / DOCX 简历批量分析。
- DOCX 和可复制文字 PDF 会先在本地抽取文本，再调用 DeepSeek 分析。
- 扫描版或图片型 PDF 会转图片后调用 Kimi 视觉模型解析。
- 支持岗位名称、JD 描述、薪资上下限结构化输入。
- 输出候选人排名、评分、匹配率、优缺点、参考薪资、面试题。
- 报告导出到 `data/outputs/`，支持 Markdown 和 HTML。
- 内置模拟 JD 和模拟简历，便于快速体验。

## 安装

建议使用 Python 3.11+。

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
```

## 配置 API Key

复制 `.env.example` 为 `.env`，填入自己的 Key：

```env
KIMI_API_KEY=your-kimi-api-key
DEEPSEEK_API_KEY=your-deepseek-api-key
```

也可以直接在 PowerShell 当前会话设置：

```powershell
$env:KIMI_API_KEY="your-kimi-api-key"
$env:DEEPSEEK_API_KEY="your-deepseek-api-key"
```

不要把 `.env` 或真实 API Key 提交到 GitHub。

## 启动

```powershell
python run.py
```

打开浏览器访问：

```text
http://localhost:8501
```

## 使用流程

1. 在左侧填写岗位名称、JD 描述、薪资下限和薪资上限。
2. 上传 PDF / DOCX 简历，或点击“使用示例数据”。
3. 设置“仅为排名前 N 位生成面试题”，用于控制速度和 API 消耗。
4. 点击“开始智能分析”。
5. 查看候选人排名、详情、解析结果，并下载报告。

## API 调用次数

设本次分析共有 `N` 份简历，其中 `S` 份是扫描版/图片型 PDF，需要 Kimi 视觉解析；面试题为前 `Q` 位候选人生成。

- 可复制文字 PDF / DOCX：每份调用 DeepSeek 2 次，分别用于简历解析和综合分析。
- 扫描版 PDF：每份调用 Kimi 1 次用于视觉解析，再调用 DeepSeek 1 次用于综合分析。
- 面试题：前 `Q` 位候选人各调用 DeepSeek 1 次。

总计：

```text
Kimi = S
DeepSeek = 2N - S + Q
```

## 目录结构

```text
src/                 应用源码
scripts/             样例数据生成脚本
data/sample/         模拟样例数据
data/outputs/        报告输出目录
run.py               Streamlit 启动入口
requirements.txt     Python 依赖
.env.example         环境变量示例
```

## 注意事项

- 本工具仅用于招聘辅助参考，不应作为唯一录用依据。
- 不要上传或提交真实敏感简历到公开仓库。
- Kimi 只在扫描版/图片型 PDF 场景调用；普通文本 PDF 通常不会消耗 Kimi token。
- 生成报告位于 `data/outputs/`，默认不会被 Git 跟踪。
