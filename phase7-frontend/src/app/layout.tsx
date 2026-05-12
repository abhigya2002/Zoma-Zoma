import type { Metadata } from 'next'
import { Inter, Lexend } from 'next/font/google'
import './globals.css'

const inter = Inter({ 
  subsets: ['latin'],
  variable: '--font-inter'
})

const lexend = Lexend({ 
  subsets: ['latin'],
  variable: '--font-lexend'
})

export const metadata: Metadata = {
  title: 'zomato.rec - Personal Recommendations',
  description: 'Find personalized restaurant recommendations based on your preferences',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" className="light">
      <head>
        {/* eslint-disable-next-line @next/next/no-page-custom-font */}
        <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap" />
      </head>
      <body className={`${inter.variable} ${lexend.variable} antialiased`}>
        {children}
      </body>
    </html>
  )
}
