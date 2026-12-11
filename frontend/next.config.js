/** @type {import('next').NextConfig} */
const nextConfig = {
  // Next treats 127.0.0.1 and localhost as different sites and blocks one of
  // them in development. Without this, opening the page on 127.0.0.1 renders
  // fine but silently refuses to talk to the backend, with no error shown.
  allowedDevOrigins: ["127.0.0.1"],

  // The backend runs on a different port. This forwards anything the page
  // asks for under /api to it, so the browser thinks it is all one site and
  // you do not have to think about CORS while developing.
  async rewrites() {
    const backend = process.env.BACKEND_URL || "http://127.0.0.1:8000";
    return [{ source: "/api/:path*", destination: `${backend}/api/:path*` }];
  },
};
module.exports = nextConfig;
