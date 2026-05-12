'use client'

import { useState } from 'react'
import Image from 'next/image'
import { MapPin, ChefHat, DollarSign, Star, Search } from 'lucide-react'

export default function HeroSection() {
  const [searchForm, setSearchForm] = useState({
    location: 'Koramangala',
    cuisine: 'Italian',
    budget: 'Any',
    rating: '4.0+'
  })

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    console.log('Search with:', searchForm)
    // TODO: Integrate with Phase 5 API
  }

  return (
    <div className="relative h-96 md:h-[500px] overflow-hidden">
      {/* Background Image */}
      <div className="absolute inset-0">
        <div className="absolute inset-0 z-10 bg-gradient-to-r from-black/60 to-black/40" />
        <Image
          src="https://images.unsplash.com/photo-1414235077428-338989a2e8c0?w=1920&h=600&fit=crop"
          alt="Restaurant interior"
          fill
          className="object-cover"
          priority
          sizes="100vw"
        />
      </div>

      {/* Content Overlay */}
      <div className="relative z-10 flex flex-col items-center justify-center h-full text-white px-4">
        <h1 className="text-4xl md:text-5xl lg:text-6xl font-bold text-center mb-4">
          Discover the best of Namma Ooru
        </h1>
        
        {/* Search Form */}
        <form onSubmit={handleSearch} className="w-full max-w-4xl mt-8">
          <div className="bg-white rounded-xl shadow-soft p-2 md:p-4">
            <div className="grid grid-cols-1 md:grid-cols-4 gap-2 md:gap-4">
              {/* Location */}
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <MapPin className="h-4 w-4 text-gray-400" />
                </div>
                <input
                  type="text"
                  value={searchForm.location}
                  onChange={(e) => setSearchForm({ ...searchForm, location: e.target.value })}
                  className="input-field pl-10 text-gray-900"
                  placeholder="Location"
                />
              </div>

              {/* Cuisine */}
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <ChefHat className="h-4 w-4 text-gray-400" />
                </div>
                <input
                  type="text"
                  value={searchForm.cuisine}
                  onChange={(e) => setSearchForm({ ...searchForm, cuisine: e.target.value })}
                  className="input-field pl-10 text-gray-900"
                  placeholder="Cuisine"
                />
              </div>

              {/* Budget */}
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <DollarSign className="h-4 w-4 text-gray-400" />
                </div>
                <select
                  value={searchForm.budget}
                  onChange={(e) => setSearchForm({ ...searchForm, budget: e.target.value })}
                  className="input-field pl-10 text-gray-900 appearance-none"
                >
                  <option value="Any">Budget: Any</option>
                  <option value="Low">Budget: Low</option>
                  <option value="Medium">Budget: Medium</option>
                  <option value="High">Budget: High</option>
                </select>
              </div>

              {/* Rating */}
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <Star className="h-4 w-4 text-gray-400" />
                </div>
                <select
                  value={searchForm.rating}
                  onChange={(e) => setSearchForm({ ...searchForm, rating: e.target.value })}
                  className="input-field pl-10 text-gray-900 appearance-none"
                >
                  <option value="3.0+">Rating: 3.0+</option>
                  <option value="4.0+">Rating: 4.0+</option>
                  <option value="4.5+">Rating: 4.5+</option>
                </select>
              </div>
            </div>

            {/* Search Button */}
            <div className="mt-4">
              <button
                type="submit"
                className="w-full btn-primary flex items-center justify-center space-x-2"
              >
                <Search className="h-5 w-5" />
                <span>Search</span>
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  )
}
