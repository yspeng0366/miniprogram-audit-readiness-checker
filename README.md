# 微信小程序审计就绪检查 (Mini Program Audit Readiness Checker)
*Pre-submission Rule Readiness Checker for WeChat Mini Programs*

## 项目介绍
本项目工具旨在**在提交（Submission/审核）之前**检查微信小程序的配置与功能声明，确保其符合平台的基本要求。

**重要声明：**
1. 本工具不执行提交操作，不自动触发任何审核流程。
2. 本工具不调用微信官方任何 API 或插件，所有检查均在本地完成。
3. 检查重点在于：实体类型与类目权限映射、深度合成（AI）功能限制声明、隐私协议关键信息完整性。

## 模块说明
本项目包含四个核心逻辑模块（位于 `src/` 目录下）：

1. **`entity_category_rules.py`**: 实体类型与功能类目映射器。
   校验当前业务主体（个人/企业）是否申请了当前所选的功能类目。例如，个人主体无法申请电商、短视频或 AI 深度合成等受限类目。
2. **`deep_synthesis_detector.py`**: 深度合成功能探测器。
   通过特征词（Feature Keywords）检测系统是否集成了 AI 生图、AI 视频生成、AI 问答等深度合成能力。配合主体类型确认其合规性（个人主体目前不支持相关 AI 生成能力）。
3. **`privacy_manifest_checker.py`**: 隐私声明完整性检查器。
   检查小程序隐私协议弹窗是否包含了平台要求的关键字段（如：收集的个人信息类型、收集目的、收机信息联系方式、收集信息变更提示、保存期限等），并进行简单的格式规范校验。
4. **`checklist_generator.py`**: 就绪状态清单生成器。
   综合前三项结果，生成结构化的审核检查清单。输出各个模块的 `通过/失败/提示` 状态，得出最终的 `Verdict (结论)`（例如：`ready`, `not_ready`, `needs_review`），并可渲染成 Markdown 格式的检查条目。

## 快速开始 (Quickstart)

### 1. 安装依赖
检查工具代码主体仅依赖 Python 3.10+，无需外部平台库。
运行测试需要 `pytest`：
```bash
pip install pytest
```

### 2. 运行测试
```bash
cd miniprogram-audit-readiness-checker
python3 -m pytest tests/
```

### 3. 本地模拟代码调用示例
```python
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
# sys.path.insert(0, 'path/to/src')

from checklist_generator import generate_checklist, render_checklist_markdown
from privacy_manifest_checker import normalize_manifest

# 模拟准备提交的数据
submission_data = {
    "entity_type": "enterprise", # 模拟企业主体
    "category": "tools_image_processing",
    "features": ["图片裁剪", "高级滤镜"],
    "privacy_manifest": {
        "info_types": ["相册（仅写入）"],
        "purposes": ["保存处理后的图片"],
        "contact": "contact@example.com",
        "change_notice": "应用内更新提示",
        "storage_period": "60 days"
    }
}

# 执行检查
report = generate_checklist(submission_data)

if report['verdict'] == 'not_ready':
    print("提示：存在阻止提交的基础合规项，请修改后提交。")
    
md_report = render_checklist_markdown(report)
print(md_report)
```

## 配置文件说明（`config.example.yaml`）
本文件是提交描述的示例结构，字段与 `generate_checklist(submission)` 的入参一一对应：`entity_type`（示例：individual）、`category`（示例：tools_image_processing）、`features`（示例：["图片处理"]）、`privacy_manifest`（`info_types` / `purposes` / `contact` / `change_notice` / `storage_period`）。规则表本身在 `rules/` 下：`entity_category_rules.yaml`（主体/类目映射）与 `deep_synthesis_rules.yaml`（深度合成关键词 + 主体策略）；调用方把规则表读成 dict 后作为 `rules` / `keywords` 参数传给 `generate_checklist`（见模块说明），本工具不做文件读取、不调用平台接口。
*注意：所有配置值均为示例，请以最新平台规则为准替换后再使用。*

---

## 与近似项目的区别 (Differences from similar projects)
本项目专注**“提交前的本地静态规则检验”**，与其他维度的工具存在明显差异：

| 相近/对标项目 | 对方核心目标 (目的) | 本项目核心定位及差异点 |
|:---|:---|:---|
| **bx33661/miniapp-audit-skills** | 安全审计套件 (Security Audit Toolkit) | 侧重于小程序本身的代码级/Risk App漏洞安全扫描。**不与提交合规（如主体权限）混淆**，本项目不涉及底层代码逆向。 |
| **cengjinglaiguo/wechat-miniprogram-design-plugin** | 设计/UI 规范审查 (UI / Design Audit) | 侧重于设计系统一致性，对齐视觉规范。**本项目完全剥离视觉/前端UI检查**，纯数据与文本校验。 |
| **xegeng/wx-miniapp-skills** | Frida / CDP 动态审计 (Dynamic Audit) | 需要在手机端注入/进行动态调试，利用底层Hook引擎。**本项目是完全离线的、纯规则静态数据映射**。 |
| **leeliaice/miniprogram-visual-audit-skill** | 视觉/前端 UI 扫描 | 侧重于对前端页面识别和界面合规检测。**本项目对 UI 和运行状态绝缘**。 |
| **ReiSei0824/wechat-ai-miniprogram-audit** | AI 准备度评估与发布计划建议 | 偏向 AI 项目的宏观架构定位和业务发布建议（高维）。**本项目专注于平台硬性限制（例如个人不能做AI绘图）的规则表阻断校验**。 |
| **ink-sss/wechat-miniapp-audit-helper** | 批量提交 Chromium 插件 (Automated Submit Helper) | **这是个提交端的项目，自动点击 UI 提交及多窗体流转**。本项目绝不调用、不模拟任何提交点击行为，只做拦截提示。 |
| **MasterRook1e/miniapp-packguard** | 小程序包大小/依赖审计 (Package size & dep audit) | 专注于 `main-package` 依赖与超限缩减打包。**本项目不关心前端资源大小，不涉及任何工程打包构建**。 |

### 总结 (Unique Position)
在对比的上述集合中，**本项目（miniprogram-audit-readiness-checker）是唯一专注于“提交前规则就绪度（Pre-submission Rule Readiness）”的一个**。它只负责以下 4 维基础映射拦截：
1. **实体类型-类目准入映射**。
2. **个人主体-DST深度合成（AI生图）阻断**。
3. **隐私核心必填项完备门禁**。
4. **一次性审查结果 Checklist 生成**。

## 局限性说明 (Limitations)
*   **规则表时效**：平台（微信/WeChat）审核策略、个人/企业主体可用类目目录、AI相关的限制条款会随时间调整。本项目打包的默认规则（Default Rules）仅为“示例基准表”，因此**强烈需在真实提交前对照最新官方文档更新规则或使用最新配置集覆盖**。
*   **非法律意见**：本工具输出的判定不代表对外法律合规的最终权威背书，提交及运营责任归于开发者自身。
*   **不执行实际提交**：本工具不会改变你后台的配置，因此请确保将最终通过 `checklist` 检查的结果在真机/后台核对后，在执行手动/自动（第三方提交器）操作时保持配置一致。
*   **隐私列表极简性验证**：目前的 privacy 检查主要做完整性按键检查。如需校验敏感词、审核敏感内容的深度敏感逻辑，仍需您依靠人工复核。

## 致谢与灵感来源
本项目的创意源于一次真实的开发痛点复盘：
在某次针对微信小程序的实际提审中，由于业务集成了一项**“AI 智能绘图”**相关能力，而在提交审核阶段，由于主体类型是“个人（Individual）”，**规则未开放个人主体进行深度合成的准入**，导致刚上传的小程序在短时间内**被直接拒审（驳回）**。为了防止在部署与提审链路中浪费贵重的提审额度，必须在前置阶段静态查杀实体主体 & 高级受限功能的不匹配状态。这就是构建该程序的初衷（*仅展示抽象痛点场景，无真实主体信息*）。

## 授权协议
本项目采用 **MIT License** 授权。
