# Design System

## Color Strategy

Restrained：以低饱和中性为主，单一品牌蓝作为强调色，占比 ≤10%。

医疗场景需要长时间阅读，背景使用真正的近白色（不暖不冷），文字使用深青灰，强调色使用冷静的蓝绿色，传递专业与可信。

| Token | OKLCH | HEX | 用途 |
|-------|-------|-----|------|
| `--bg` | oklch(0.99 0.002 230) | #FAFBFC | 页面背景 |
| `--surface` | oklch(0.98 0.004 230) | #F7F8FA | 卡片、面板背景 |
| `--surface-2` | oklch(0.95 0.006 230) | #EEF0F3 | 悬停、二级面板 |
| `--ink` | oklch(0.25 0.02 230) | #1F2937 | 主标题、正文 |
| `--ink-muted` | oklch(0.45 0.015 230) | #5E6A78 | 次要文字、说明 |
| `--brand` | oklch(0.55 0.12 210) | #0D9488 | 主按钮、链接、关键标识 |
| `--brand-hover` | oklch(0.48 0.13 210) | #0F766E | 悬停态 |
| `--brand-bg` | oklch(0.95 0.05 210) | #CCFBF1 | 轻量品牌背景 |
| `--danger` | oklch(0.55 0.18 25) | #DC2626 | 删除、错误 |
| `--warning` | oklch(0.70 0.14 85) | #F59E0B | 警告 |
| `--success` | oklch(0.65 0.12 145) | #16A34A | 成功 |
| `--border` | oklch(0.88 0.01 230) | #D1D5DB | 边框、分隔线 |

## Typography

- 主字体：`Inter, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif`
- 等宽数据：`"SF Mono", "Fira Code", monospace`
- 标题字重：600–700
- 正文字重：400
- 行高：正文 1.6，标题 1.2–1.3
- 最大行长：72ch

## Layout

- 应用采用左侧固定导航（220px）+ 右侧主内容区。
- 主内容区最大宽度 1280px，水平居中，内边距 32px。
- 卡片圆角 12px，按钮圆角 8px，标签圆角 999px。
- 使用 CSS Grid 做 2D 布局，Flexbox 做 1D 排列。

## Components

- **Sidebar**：品牌色标识 + 图标导航，当前项使用 `--surface-2` 背景 + `--brand` 左边框。
- **Card**：白底、`--border` 边框、12px 圆角、16px 内边距，无投影（仅用边框）。
- **Button**：
  - Primary：`--brand` 背景，白色文字，8px 圆角。
  - Secondary：透明背景，`--border` 边框，`--ink` 文字。
- **Form**：标签在上方，输入框 8px 圆角，聚焦时 2px `--brand` 轮廓。
- **AI Output Block**：`--brand-bg` 轻背景，顶部带 "AI 辅助建议" 标签与免责声明。

## Motion

- 页面切换：淡入 200ms ease-out。
- 列表加载：逐项淡入，stagger 30ms。
- 按钮悬停：背景色 150ms ease。
- 尊重 `prefers-reduced-motion: reduce`：所有动画变为透明度过渡或即时切换。

## Z-Index Scale

- dropdown / tooltip: 100
- sticky sidebar header: 200
- modal backdrop: 300
- modal: 400
- toast: 500
