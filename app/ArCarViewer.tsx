'use client';

import { useEffect, useRef, useState } from 'react';

type ViewerElement = HTMLElement & {
  canActivateAR?: boolean;
  availableAnimations?: string[];
  animationName?: string;
  animationCrossfadeDuration?: number;
  currentTime?: number;
  duration?: number;
  timeScale?: number;
  play?: (options?: { repetitions: number; pingpong: boolean }) => void;
  pause?: () => void;
};

type ProgressEvent = CustomEvent<{
  totalProgress: number;
}>;

type DoorState = 'closed' | 'opening' | 'open' | 'closing';

const DOOR_ANIMATION = 'DoorsOpen';

export default function ArCarViewer() {
  const viewerRef = useRef<ViewerElement>(null);
  const doorMotionRef = useRef<'opening' | 'closing' | null>(null);
  const [progress, setProgress] = useState(0);
  const [state, setState] = useState<'loading' | 'ready' | 'error'>('loading');
  const [arReady, setArReady] = useState(false);
  const [doorAnimationReady, setDoorAnimationReady] = useState(false);
  const [doorState, setDoorState] = useState<DoorState>('closed');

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

      const hasDoorAnimation = Boolean(
        viewer.availableAnimations?.includes(DOOR_ANIMATION),
      );
      setDoorAnimationReady(hasDoorAnimation);

      if (hasDoorAnimation) {
        viewer.animationName = DOOR_ANIMATION;
        viewer.animationCrossfadeDuration = 0;
        viewer.currentTime = 0;
        viewer.timeScale = 1;
        viewer.pause?.();
        setDoorState('closed');
      }
    };
    const handleError = () => {
      setState('error');
      setDoorAnimationReady(false);
    };
    const handleArStatus = (event: Event) => {
      const status = (event as CustomEvent<{ status?: string }>).detail?.status;
      if (status === 'failed') setState('error');
    };
    const handleAnimationFinished = () => {
      if (doorMotionRef.current === 'opening') setDoorState('open');
      if (doorMotionRef.current === 'closing') setDoorState('closed');
      doorMotionRef.current = null;
    };

    viewer.addEventListener('progress', handleProgress);
    viewer.addEventListener('load', handleLoad);
    viewer.addEventListener('error', handleError);
    viewer.addEventListener('ar-status', handleArStatus);
    viewer.addEventListener('finished', handleAnimationFinished);

    window.customElements.whenDefined('model-viewer').then(() => {
      setArReady(Boolean(viewer.canActivateAR));
    });

    return () => {
      viewer.removeEventListener('progress', handleProgress);
      viewer.removeEventListener('load', handleLoad);
      viewer.removeEventListener('error', handleError);
      viewer.removeEventListener('ar-status', handleArStatus);
      viewer.removeEventListener('finished', handleAnimationFinished);
    };
  }, []);

  const playDoorAnimation = (target: 'open' | 'closed') => {
    const viewer = viewerRef.current;
    if (!viewer || !doorAnimationReady || !viewer.play) return;

    viewer.pause?.();
    viewer.animationName = DOOR_ANIMATION;
    viewer.animationCrossfadeDuration = 0;

    if (target === 'open') {
      viewer.currentTime = 0;
      viewer.timeScale = 1;
      doorMotionRef.current = 'opening';
      setDoorState('opening');
    } else {
      viewer.currentTime = Math.max((viewer.duration ?? 0) - 0.001, 0);
      viewer.timeScale = -1;
      doorMotionRef.current = 'closing';
      setDoorState('closing');
    }

    viewer.play({ repetitions: 1, pingpong: false });
  };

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
        src="/models/Xiaomi-SU7-Doors.glb"
        ios-src="/models/Xiaomi-SU7-Doors.usdz"
        alt="一台可以开合四扇车门的白色 Xiaomi SU7 轿车 3D 模型"
        animation-name={DOOR_ANIMATION}
        animation-crossfade-duration="0"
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

      <div className="door-controls" role="group" aria-label="车门动画控制">
        <span className="door-control-status" aria-live="polite">
          {!doorAnimationReady
            ? state === 'ready'
              ? '暂无车门动画'
              : '动画载入中'
            : doorState === 'opening'
              ? '车门开启中'
              : doorState === 'closing'
                ? '车门关闭中'
                : doorState === 'open'
                  ? '四门已打开'
                  : '四门已关闭'}
        </span>
        <button
          className="door-control-button"
          type="button"
          aria-pressed={doorState === 'open'}
          disabled={!doorAnimationReady || doorState !== 'closed'}
          onClick={() => playDoorAnimation('open')}
        >
          打开车门
        </button>
        <button
          className="door-control-button"
          type="button"
          aria-pressed={doorState === 'closed'}
          disabled={!doorAnimationReady || doorState !== 'open'}
          onClick={() => playDoorAnimation('closed')}
        >
          关闭车门
        </button>
      </div>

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
