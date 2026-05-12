'use client'

import Link from 'next/link'
import { Search, User, Menu } from 'lucide-react'
import { useState } from 'react'

export default function Header() {
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false)

  return (
    <header className="bg-white shadow-sm sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          {/* Logo */}
          <Link href="/" className="flex items-center">
            <span className="text-2xl font-bold text-primary-600">BengaluruEats</span>
          </Link>

          {/* Desktop Navigation */}
          <nav className="hidden md:flex space-x-8">
            <Link href="/explore" className="text-gray-700 hover:text-primary-600 transition-colors">
              Explore
            </Link>
            <Link href="/cuisines" className="text-gray-700 hover:text-primary-600 transition-colors">
              Cuisines
            </Link>
            <Link href="/budget-eats" className="text-gray-700 hover:text-primary-600 transition-colors">
              Budget Eats
            </Link>
            <Link href="/trending" className="text-gray-700 hover:text-primary-600 transition-colors">
              Trending
            </Link>
          </nav>

          {/* Desktop Actions */}
          <div className="hidden md:flex items-center space-x-4">
            <button className="p-2 text-gray-600 hover:text-primary-600 transition-colors">
              <Search className="h-5 w-5" />
            </button>
            <button className="btn-primary">
              Sign In
            </button>
          </div>

          {/* Mobile menu button */}
          <div className="md:hidden">
            <button
              onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
              className="p-2 text-gray-600 hover:text-primary-600 transition-colors"
            >
              <Menu className="h-6 w-6" />
            </button>
          </div>
        </div>

        {/* Mobile Navigation */}
        {isMobileMenuOpen && (
          <div className="md:hidden border-t border-gray-200 py-4">
            <nav className="flex flex-col space-y-4">
              <Link href="/explore" className="text-gray-700 hover:text-primary-600 transition-colors">
                Explore
              </Link>
              <Link href="/cuisines" className="text-gray-700 hover:text-primary-600 transition-colors">
                Cuisines
              </Link>
              <Link href="/budget-eats" className="text-gray-700 hover:text-primary-600 transition-colors">
                Budget Eats
              </Link>
              <Link href="/trending" className="text-gray-700 hover:text-primary-600 transition-colors">
                Trending
              </Link>
              <button className="btn-primary w-full">
                Sign In
              </button>
            </nav>
          </div>
        )}
      </div>
    </header>
  )
}
