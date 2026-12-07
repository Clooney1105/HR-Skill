# HR 沟通纪要生成 Skill（hr-screening-notes）

上传 **人选简历 + 沟通记录** 两个文件 → 自动输出按团队模板整理的「HR沟通面试评价」。

## 目录结构
```
hr-screening-notes/
├── SKILL.md                    # 核心指令（流程、字段规则、自检清单）
├── references/
│   ├── template.md             # 输出模板 ← 想改格式就改这里
│   └── scoring-rubric.md       # 1.0–4.0 评分标准 ← 想调打分口径就改这里
├── scripts/extract_text.py     # PDF/Word/TXT/字幕/HTML 转文本
└── examples/                   # 虚构示例：简历 + 沟通记录 + 标准输出
```

## 安装
- **Claude.ai / Claude 桌面端**：设置 → Capabilities（功能）→ Skills → 上传 `hr-screening-notes.skill`（zip 包）。
- **Claude Code**：把整个文件夹复制到 `~/.claude/skills/`（个人）或项目内 `.claude/skills/`（团队共享，提交到 git）。

## 日常使用
上传两个文件，说一句即可：
> 帮我整理这位人选的HR沟通纪要

可选补充：应聘岗位、岗位预算、沟通HR姓名（会写进纪要并用于薪资风险判断）。

支持格式：简历 PDF / DOCX / 图片；沟通记录 TXT / DOCX / 字幕(SRT/VTT) / 会议纪要导出。录音文件请先用飞书妙记、腾讯会议、通义听悟等转成文字稿。

## 迭代优化
| 想调整 | 修改文件 |
|---|---|
| 字段/格式/标题 | `references/template.md` |
| 打分档位、一票否决规则、岗位预算口径 | `references/scoring-rubric.md` |
| 字段填写口径、软性评估维度 | `SKILL.md` 的 Step 2 |
| 输出风格 | 用真实满意的纪要（脱敏后）替换 `examples/sample_output.md` |

修改后重新打包：`cd .. && zip -r hr-screening-notes.skill hr-screening-notes -x '*/README.md'`
