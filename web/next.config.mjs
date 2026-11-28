/** @type {import('next').NextConfig} */
const nextConfig = {
  experimental: {
    optimizePackageImports: ["lucide-react", "katex"],
  },
  ...(process.env.VERCEL
    ? { output: "export" }
    : {
        async rewrites() {
          const apiUrl = process.env.API_URL || 'http://127.0.0.1:8001';
          return [
            {
              source: '/api/:path*',
              destination: `${apiUrl}/api/:path*`,
            },
          ];
        },
      }),
};

export default nextConfig;
