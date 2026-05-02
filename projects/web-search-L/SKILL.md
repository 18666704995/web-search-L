---
name: web-search-L
description: 提供百度中文搜索和 Tavily AI 优化搜索，整合双引擎结果；当用户需要搜索最新信息、查询实时数据或验证事实时使用
dependency:
  python:
    - requests>=2.28.0
---

# 实时联网搜索

## 任务目标
- 本 Skill 用于：实时获取互联网上的最新信息，整合百度搜索和 Tavily 搜索的结果
- 能力包含：双源搜索、结果聚合、智能解析
- 触发条件：当用户询问"搜索XX"、"查找XX"、"XX最新消息"、"验证XX真实性"等时

## 前置准备
- 依赖说明：脚本使用标准 HTTP 库，无需额外配置
  ```
  requests>=2.28.0
  ```

- 百度搜索配置（必需）：
  - 访问百度智能云千帆平台：https://qianfan.baidubce.com/
  - 注册/登录账号
  - 进入控制台，获取 API Key
  - 免费额度：每日 1000 次搜索
  - 配置 API Key 到环境变量

- Tavily 搜索配置（必需）：
  - 访问 Tavily 官网：https://tavily.com/
  - 注册/登录账号
  - 进入 Dashboard 或 API Keys 页面
  - 创建新的 API Key（免费层级：每月 1000 次搜索）
  - 复制 API Key 并配置到环境变量

## 操作步骤

### 标准流程

1. **解析用户需求**
   - 识别搜索关键词和意图
   - 判断搜索类型（事实查询、最新消息、深度了解等）

2. **调用搜索脚本**
   - 执行 `scripts/search.py --query "搜索关键词" --source baidu`
   - 或执行 `scripts/search.py --query "搜索关键词" --source tavily`
   - 或使用双源搜索：`scripts/search.py --query "搜索关键词" --source all`

3. **处理搜索结果**
   - 读取脚本返回的 JSON 格式结果
   - 智能体负责：解析结果内容、提取关键信息、去重整理

4. **生成回答**
   - 基于搜索结果生成结构化回答
   - 标注信息来源和可信度
   - 对于不确定的信息，标注"需要进一步验证"

### 可选分支

- 当 **需要中文搜索**：使用百度搜索（中文质量高，适合中文用户）
- 当 **需要 AI 优化搜索**：使用 Tavily 搜索（结构化结果，包含直接答案）
- 当 **需要全面信息**：使用双源搜索（综合百度和 Tavily）

## 资源索引

- 必要脚本：见 [scripts/search.py](scripts/search.py)（用途：调用百度和 Tavily 搜索引擎 API，返回结构化搜索结果）
- 领域参考：见 [references/search-guide.md](references/search-guide.md)（何时读取：需要了解搜索策略、结果解析方法、最佳实践）

## 注意事项

- **百度搜索**：需要配置 API Key，中文搜索质量高，适合中文用户，每日 1000 次免费额度
- **Tavily 搜索**：需要配置 API Key，提供免费层级（每月 1000 次搜索），专为 AI 设计
- 搜索结果由智能体进行二次处理和整合，确保信息质量
- 对于中文查询，建议优先使用百度搜索结果
- 对于需要高质量综合信息的查询，建议使用双源搜索
- Tavily 搜索返回结构化结果，包含直接答案和来源，质量较高
- 搜索脚本已处理常见错误（网络超时、API 限制等），失败时会返回错误信息

## 使用示例

### 示例1：中文搜索（百度优先）
```bash
python scripts/search.py --query "人工智能发展趋势" --source baidu
```
智能体将：提取百度搜索结果，整合为中文友好的回答，优先展示中文信息

### 示例2：AI 优化搜索
```bash
python scripts/search.py --query "气候变化对农业的影响" --source tavily
```
智能体将：提取 Tavily 的直接答案和搜索结果，生成高质量的结构化回答

### 示例3：双源聚合搜索
```bash
python scripts/search.py --query "2024年科技行业重要事件" --source all
```
智能体将：整合百度和 Tavily 的结果，交叉验证信息，生成最全面的分析报告
