/** @type {import('next').NextConfig} */
const nextConfig = {
  // 教材(content/ の JSON と画像)はログインと権限を確かめてから API で返すので、public には置かない。
  // サーバーの関数から読めるようにデプロイに含める
  experimental: {
    outputFileTracingIncludes: {
      '/api/img/[...path]': ['./content/**/*'],
      '/play/[course]/[chapter]': ['./content/**/*.json'],
      '/': ['./content/**/*.json'],
    },
  },
};
export default nextConfig;
