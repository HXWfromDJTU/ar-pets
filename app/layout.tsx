import type { Metadata, Viewport } from 'next';
import Script from 'next/script';
import './globals.css';

const siteUrl = process.env.NEXT_PUBLIC_SITE_URL ?? 'http://localhost:3000';

export const metadata: Metadata = {
  metadataBase: new URL(siteUrl),
  title: 'AR Car Lab — iPhone AR Demo',
  description: '在网页中开合 Xiaomi SU7 的四扇车门，并通过 iPhone AR Quick Look 放进真实空间。',
  openGraph: {
    title: 'AR Car Lab — 把车，开进现实。',
    description: 'iPhone AR Demo · 打开 Xiaomi SU7 的四扇车门，再放进真实空间。',
    type: 'website',
    locale: 'zh_CN',
    images: [
      {
        url: '/og.png',
        width: 1200,
        height: 630,
        alt: '把 Xiaomi SU7 开进现实。iPhone AR Demo',
      },
    ],
  },
  twitter: {
    card: 'summary_large_image',
    title: 'AR Car Lab — 把车，开进现实。',
    description: 'iPhone AR Demo · 打开 Xiaomi SU7 的四扇车门，再放进真实空间。',
    images: ['/og.png'],
  },
};

export const viewport: Viewport = {
  width: 'device-width',
  initialScale: 1,
  viewportFit: 'cover',
  themeColor: '#0b0c0f',
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="zh-CN">
      <head>
        <Script
          type="module"
          src="/vendor/model-viewer.min.js"
          strategy="beforeInteractive"
        />
      </head>
      <body>{children}</body>
    </html>
  );
}
