const fs = require('fs');

// ایجاد package.json بدون BOM
const packageJson = {
  name: "clinic-frontend",
  version: "1.0.0",
  scripts: {
    dev: "next dev",
    build: "next build",
    start: "next start",
    lint: "next lint"
  },
  dependencies: {
    "next": "14.0.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "lucide-react": "^0.294.0",
    "axios": "^1.6.0",
    "date-fns": "^2.30.0",
    "clsx": "^2.0.0",
    "tailwind-merge": "^2.0.0"
  },
  devDependencies: {
    "tailwindcss": "^3.3.0",
    "typescript": "^5.2.2",
    "@types/node": "^20.8.0",
    "@types/react": "^18.2.25",
    "@types/react-dom": "^18.2.11",
    "autoprefixer": "^10.4.16",
    "postcss": "^8.4.31",
    "eslint": "^8.51.0",
    "eslint-config-next": "14.0.0"
  }
};

fs.writeFileSync('package.json', JSON.stringify(packageJson, null, 2));

// ایجاد next.config.js
const nextConfigContent = `/** @type {import('next').NextConfig} */
const nextConfig = {
  experimental: {
    appDir: true,
  },
}

module.exports = nextConfig`;

fs.writeFileSync('next.config.js', nextConfigContent);

console.log('✅ فایل‌ها با موفقیت ایجاد شدند');
console.log('📦 حالا دستورات زیر را اجرا کن:');
console.log('npm install');
console.log('npm run dev');