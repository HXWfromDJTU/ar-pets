import ArCarViewer from './ArCarViewer';

const steps = [
  {
    number: '01',
    title: '同一网络',
    description: '让 iPhone 与这台 Mac 连接同一个 Wi-Fi。',
  },
  {
    number: '02',
    title: 'Safari 打开',
    description: '在 iPhone Safari 中输入启动命令打印的 iPhone 地址。',
  },
  {
    number: '03',
    title: '放进空间',
    description: '点「在空间中查看」，扫描桌面或地面后轻点放置。',
  },
];

export default function Home() {
  return (
    <main className="demo-shell">
      <header className="topbar">
        <a className="brand" href="#viewer" aria-label="AR Car Lab 首页">
          <span className="brand-mark" aria-hidden="true">
            AR
          </span>
          <span className="brand-name">
            CAR LAB <small>LOCAL DEMO</small>
          </span>
        </a>

        <div className="local-status" role="status">
          <span className="status-dot" aria-hidden="true" />
          本地运行中
        </div>
      </header>

      <section className="hero" aria-labelledby="demo-title">
        <div className="hero-copy">
          <p className="eyebrow">IPHONE · AR QUICK LOOK</p>
          <h1 id="demo-title">
            把车，
            <span>开进现实。</span>
          </h1>
          <p className="intro">
            先在网页里打开这台 Xiaomi SU7 的四扇车门，再用 iPhone
            把动画车模放到真实空间中。不需要安装 App。
          </p>

          <div className="feature-row" aria-label="Demo 特性">
            <span>触控旋转</span>
            <span>双指缩放</span>
            <span>车门动画</span>
            <span>原生 AR</span>
          </div>
        </div>

        <div className="viewer-column" id="viewer">
          <div className="viewer-frame">
            <div className="frame-label" aria-hidden="true">
              <span>XIAOMI SU7 / 001</span>
              <span>LIVE 3D</span>
            </div>
            <ArCarViewer />
          </div>

          <p className="touch-hint">
            <span aria-hidden="true">↔</span>
            拖动旋转 · 双指缩放
          </p>
        </div>
      </section>

      <section className="how-to" aria-labelledby="how-to-title">
        <div className="how-to-heading">
          <p className="eyebrow">3 STEPS</p>
          <h2 id="how-to-title">用 iPhone 开始</h2>
        </div>

        <ol className="steps">
          {steps.map((step) => (
            <li key={step.number}>
              <span className="step-number">{step.number}</span>
              <div>
                <h3>{step.title}</h3>
                <p>{step.description}</p>
                {step.number === '02' ? (
                  <code className="demo-address">http://&lt;Mac 局域网 IP&gt;:3000</code>
                ) : null}
              </div>
            </li>
          ))}
        </ol>
      </section>

      <footer className="footer">
        <p>网页与模型均由当前 Mac 提供；相机画面不会上传到本项目。</p>
        <p>
          Model:{' '}
          <a
            href="https://sketchfab.com/3d-models/xiaomi-su7-ca2cda599f5341068c992c9f44551bf9"
            target="_blank"
            rel="noreferrer"
          >
            Xiaomi SU7 · Mona x Supercars (@Car2022)
          </a>
          {' · '}
          <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noreferrer">
            CC BY 4.0
          </a>
        </p>
        <p>非小米官方项目；未获小米背书，相关名称与商标归其权利人所有。</p>
      </footer>
    </main>
  );
}
