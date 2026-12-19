<template>
  <footer class="site-footer">
    <div class="footer-ornament footer-ornament-left"></div>
    <div class="footer-ornament footer-ornament-right"></div>
    <div class="home-shell footer-main">
      <div class="footer-brand">
        <a href="/" class="footer-logo-link">
          <img src="@/assets/images/index/logo.png" alt="广东省岭南工商第一技师学院" class="footer-logo" />
        </a>
        <div class="footer-brand-text">
          <div class="footer-brand-title">课程思政素材库</div>
          <div class="footer-brand-sub">汇聚思政资源 · 服务课程育人</div>
        </div>
      </div>
      <div class="footer-links">
        <div class="link-group-title">快捷入口</div>
        <ul class="link-list">
          <li><a href="/login">管理员登录</a></li>
          <li><a :href="docsUrl" target="_blank" rel="noopener">文档手册</a></li>
          <li><a href="/apidocs" target="_blank" rel="noopener">API接口平台</a></li>
          <li><a href="/about">关于网站</a></li>
        </ul>
      </div>
    </div>
    <div class="footer-bottom">
      <div class="home-shell footer-bottom-inner">
        <span>©2025 广东省岭南工商第一技师学院 思想政治课教学部 版权所有</span>
        <span class="version-badge">主版本 3.0</span>
      </div>
    </div>
  </footer>
</template>

<script setup>
const docsUrl = import.meta.env.VITE_DOCS_URL
</script>

<style scoped>
.home-shell {
  width: min(1220px, calc(100% - 32px));
  margin: 0 auto;
}

.site-footer {
  position: relative;
  overflow: hidden;
  margin-top: 54px;
  color: #f5e7d3;
  background:
    radial-gradient(520px 260px at 92% 12%, rgba(238, 180, 88, 0.13), transparent 65%),
    linear-gradient(135deg, #320507 0%, #57080d 48%, #7c0c12 100%);
}

.site-footer::before {
  position: absolute;
  top: 0;
  right: 0;
  left: 0;
  height: 3px;
  content: '';
  background: linear-gradient(90deg, transparent, #e1b45e 18%, #ffe6a6 50%, #e1b45e 82%, transparent);
}

.footer-ornament {
  position: absolute;
  pointer-events: none;
  border: 1px solid rgba(245, 211, 143, 0.12);
  border-radius: 50%;
}

.footer-ornament-left {
  bottom: -240px;
  left: -120px;
  width: 420px;
  height: 420px;
}

.footer-ornament-right {
  top: -280px;
  right: -100px;
  width: 500px;
  height: 500px;
}

.footer-main {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 40px;
  padding-top: 42px;
  padding-bottom: 34px;
}

.footer-brand {
  display: flex;
  align-items: center;
  gap: 22px;
  min-width: 0;
}

.footer-logo-link {
  display: inline-flex;
  flex-shrink: 0;
}

.footer-logo {
  display: block;
  width: auto;
  height: 54px;
  max-width: 360px;
  object-fit: contain;
  filter: drop-shadow(0 3px 8px rgba(0, 0, 0, 0.2));
}

.footer-brand-text {
  padding-left: 22px;
  border-left: 1px solid rgba(245, 211, 143, 0.25);
}

.footer-brand-title {
  margin-bottom: 6px;
  color: #fff2d8;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 21px;
  font-weight: 700;
  letter-spacing: 2px;
}

.footer-brand-sub {
  color: rgba(255, 235, 211, 0.58);
  font-size: 13px;
  letter-spacing: 1.5px;
}

.footer-links {
  text-align: right;
}

.link-group-title {
  margin-bottom: 12px;
  color: #e2b86b;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 14px;
  font-weight: 600;
  letter-spacing: 2px;
}

.link-list {
  display: flex;
  align-items: center;
  gap: 10px 24px;
  padding: 0;
  margin: 0;
  list-style: none;
}

.link-list a {
  position: relative;
  color: rgba(255, 240, 224, 0.74);
  font-size: 14px;
  text-decoration: none;
  transition: color 0.2s;
}

.link-list a::after {
  position: absolute;
  right: 0;
  bottom: -5px;
  left: 0;
  height: 1px;
  content: '';
  background: #e2b86b;
  transform: scaleX(0);
  transition: transform 0.2s;
}

.link-list a:hover {
  color: #ffe4a8;
}

.link-list a:hover::after {
  transform: scaleX(1);
}

.footer-bottom {
  position: relative;
  z-index: 1;
  border-top: 1px solid rgba(245, 211, 143, 0.13);
  background: rgba(20, 0, 2, 0.18);
}

.footer-bottom-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding-top: 15px;
  padding-bottom: 16px;
  color: rgba(255, 235, 211, 0.55);
  font-size: 13px;
  letter-spacing: 0.5px;
}

.version-badge {
  padding: 3px 12px;
  color: rgba(255, 225, 165, 0.78);
  font-size: 12px;
  background: rgba(255, 214, 137, 0.08);
  border: 1px solid rgba(245, 211, 143, 0.2);
  border-radius: 999px;
}

@media (max-width: 800px) {
  .footer-main {
    flex-direction: column;
    align-items: flex-start;
    gap: 26px;
    padding-top: 34px;
    padding-bottom: 26px;
  }

  .footer-links {
    text-align: left;
  }

  .link-list {
    flex-wrap: wrap;
  }

  .footer-bottom-inner {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
}

@media (max-width: 560px) {
  .footer-brand {
    align-items: flex-start;
    flex-direction: column;
    gap: 14px;
  }

  .footer-logo {
    height: 42px;
    max-width: 100%;
  }

  .footer-brand-text {
    padding-left: 0;
    border-left: none;
  }
}
</style>
