'use client';

import { useEffect, useRef, useState } from 'react';

type ViewerElement = HTMLElement & {
  canActivateAR?: boolean;
};

type ProgressEvent = CustomEvent<{
  totalProgress: number;
}>;

export default function ArCarViewer() {
  const viewerRef = useRef<ViewerElement>(null);
  const [progress, setProgress] = useState(0);
  const [state, setState] = useState<'loading' | 'ready' | 'error'>('loading');
  const [arReady, setArReady] = useState(false);

  useEffect(() => {
    const viewer = viewerRef.current;

    if (!viewer) return;

    const handleProgress = (event: Event) => {
      const nextProgress = (event as ProgressEvent).detail?.totalProgress ?? 0;
      setProgress(Math.round(nextProgress * 100));
    };
    const handleLoad = () => {
      setProgress(100);
      setState('ready');
      setArReady(Boolean(viewer.canActivateAR));
    };
    const handleError = () => setState('error');
    const handleArStatus = (event: Event) => {
      const status = (event as CustomEvent<{ status?: string }>).detail?.status;
      if (status === 'failed') setState('error');
    };

    viewer.addEventListener('progress', handleProgress);
    viewer.addEventListener('load', handleLoad);
    viewer.addEventListener('error', handleError);
    viewer.addEventListener('ar-status', handleArStatus);

    window.customElements.whenDefined('model-viewer').then(() => {
      setArReady(Boolean(viewer.canActivateAR));
    });

    return () => {
      viewer.removeEventListener('progress', handleProgress);
      viewer.removeEventListener('load', handleLoad);
      viewer.removeEventListener('error', handleError);
      viewer.removeEventListener('ar-status', handleArStatus);
    };
  }, []);

  const statusLabel =
    state === 'error'
      ? '模型载入失败，请刷新页面'
      : state === 'ready'
        ? arReady
          ? '3D 已就绪 · AR 可用'
          : '3D 已就绪 · 请用 iPhone 进入 AR'
        : `正在载入车模 ${progress}%`;

  return (
    <div className="model-stage">
      <model-viewer
        ref={viewerRef}
        className="car-viewer"
        src="/models/Xiaomi-SU7.glb"
        ios-src="/models/Xiaomi-SU7.usdz"
        alt="一台白色 Xiaomi SU7 轿车的 3D 模型"
        camera-controls
        touch-action="pan-y"
        auto-rotate
        auto-rotate-delay="1200"
        rotation-per-second="18deg"
        shadow-intensity="1.35"
        shadow-softness="0.85"
        exposure="1.08"
        camera-orbit="35deg 67deg 105%"
        min-camera-orbit="auto 42deg 70%"
        max-camera-orbit="auto 92deg 180%"
        interaction-prompt="auto"
        ar
        ar-modes="quick-look"
        ar-placement="floor"
        ar-scale="auto"
      >
        <button className="ar-button" slot="ar-button" type="button">
          <span className="ar-button-icon" aria-hidden="true">
            AR
          </span>
          <span>
            在空间中查看
            <small>使用 iPhone 相机</small>
          </span>
          <span className="ar-button-arrow" aria-hidden="true">
            ↗
          </span>
        </button>

        <div
          className={`viewer-progress ${state !== 'loading' ? 'is-hidden' : ''}`}
          slot="progress-bar"
          aria-hidden="true"
        >
          <span style={{ width: `${progress}%` }} />
        </div>
      </model-viewer>

      <div
        className={`viewer-state viewer-state--${state}`}
        role="status"
        aria-live="polite"
      >
        <span aria-hidden="true" />
        {statusLabel}
      </div>
    </div>
  );
}
