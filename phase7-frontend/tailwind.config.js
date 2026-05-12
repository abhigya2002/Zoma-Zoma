/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        primary: "#E23744",
        "on-primary": "#ffffff",
        surface: "#ffffff",
        "on-surface": "#1b1b1b",
        outline: "#8f6f6e",
        "outline-variant": "#e4bebc",
        "surface-container-low": "#f6f3f2",
      },
      borderRadius: {
        DEFAULT: "8px",
        lg: "8px",
        xl: "12px",
        full: "9999px",
      },
      spacing: {
        gutter: "16px",
        md: "16px",
        sm: "8px",
        xs: "4px",
        xl: "32px",
        lg: "24px",
      },
    },
  },
  plugins: [],
}
