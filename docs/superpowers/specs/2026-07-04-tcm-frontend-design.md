# TCM Frontend Design — 中医药智能问诊平台

## 技术栈
React 18 + Vite + Tailwind CSS + ECharts v5 + React Router v6 + Axios

## 页面与路由
| 路径 | 页面 | 需登录 | 说明 |
|---|---|---|---|
| `/login` | 登录/注册页 | 否 | 水墨风登录表单 |
| `/consultation` | AI模拟问诊 | 是 | 聊天界面 + 历史会话侧栏 |
| `/herb` | 草药识别 | 否 | 图片上传 + 识别结果卡片 |
| `/graph` | 知识图谱 | 否 | ECharts 关系图全屏渲染 |

## 视觉风格：中式传统
- 暖米色底 (`#f5f0e8`)，水墨纹理背景
- 标题用衬线/楷体，正文用系统字体
- 朱砂红 (`#c43d3d`) 点缀，深棕 (`#3c2415`) 文字
- 卡片用米白 + 细边框 + 轻微投影，模拟宣纸质感

## 数据流
- JWT 存 localStorage，axios 拦截器自动注入
- 问诊：POST 发消息 → SSE 流式接收 → 逐字渲染
- 识药：FormData 上传图片 → 返回草药详情
- 图谱：GET 数据 → ECharts 渲染

## API 对接
后端地址: `http://localhost:8000`
所有端点已在 backend/ 实现，前端直接调用。
