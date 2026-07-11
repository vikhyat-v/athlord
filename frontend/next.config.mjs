/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  experimental: {
    // Streaming/SSR for progressively rendered analysis views.
    typedRoutes: true,
  },
};

export default nextConfig;
