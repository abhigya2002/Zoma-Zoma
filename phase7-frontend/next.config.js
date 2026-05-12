/** @type {import('next').NextConfig} */
const PHASE5_URL = process.env.PHASE5_URL || 'http://localhost:8003'

const nextConfig = {
  images: {
    remotePatterns: [
      {
        protocol: 'https',
        hostname: 'images.unsplash.com',
      },
      {
        protocol: 'http',
        hostname: 'localhost',
      },
    ],
  },
  async rewrites() {
    return [
      {
        source: '/api/v1/recommendations/:path*',
        destination: `${PHASE5_URL}/api/v1/recommendations/:path*`,
      },
      {
        source: '/api/v1/recommendations',
        destination: `${PHASE5_URL}/api/v1/recommendations`,
      },
      {
        source: '/health',
        destination: `${PHASE5_URL}/health`,
      },
      {
        source: '/api/monitoring/:path*',
        destination: 'http://localhost:8004/api/v1/:path*',
      },
    ]
  },
}

module.exports = nextConfig
