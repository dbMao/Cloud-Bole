# 品牌站（Next.js）

`brand-site/` 是新的 Cloud Bole 品牌叙事首页。它与现有 Vue 产品并存，本轮只承载公共首页与品牌层，不替换当前业务工作台。

## 运行
```powershell
cd brand-site
npm install

# 开发
powershell -ExecutionPolicy Bypass -File ..\scripts\dev-brand.ps1

# 构建
powershell -ExecutionPolicy Bypass -File ..\scripts\dev-brand.ps1 -Build
```

默认开发地址：`http://localhost:3000`

## 与现有 Vue 产品联动
品牌站的 CTA 默认跳转到现有 Vue 工作台。可以通过环境变量覆盖旧前端入口：

```env
NEXT_PUBLIC_LEGACY_APP_URL=http://localhost:5173
```
