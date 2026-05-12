'use client'

import { ArrowRight } from 'lucide-react'
import RestaurantCard from './RestaurantCard'

const trendingRestaurants = [
  {
    id: '1',
    name: 'Brik Oven',
    cuisine: 'Pizza, Italian',
    location: 'Koramangala',
    rating: 4.8,
    deliveryTime: '30 mins',
    costForTwo: 1200,
    image: 'https://images.unsplash.com/photo-1565299624946-b28f40a0a38a?w=400&h=300&fit=crop',
    tags: ['Best Seller']
  },
  {
    id: '2',
    name: 'MTR 1924',
    cuisine: 'South Indian',
    location: 'Jayanagar',
    rating: 4.5,
    deliveryTime: '25 mins',
    costForTwo: 800,
    image: 'https://images.unsplash.com/photo-1604504506991-1a35b1d9d1e6?w=400&h=300&fit=crop',
    tags: ['Veg']
  },
  {
    id: '3',
    name: 'The 13th Floor',
    cuisine: 'Continental, Asian',
    location: 'MG Road',
    rating: 4.9,
    deliveryTime: '45 mins',
    costForTwo: 2000,
    image: 'https://images.unsplash.com/photo-1414235077428-338989a2e8c0?w=400&h=300&fit=crop',
    tags: []
  },
  {
    id: '4',
    name: 'Toit Brewpub',
    cuisine: 'Brewery, European',
    location: 'Indiranagar',
    rating: 4.7,
    deliveryTime: '35 mins',
    costForTwo: 1500,
    image: 'https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=400&h=300&fit=crop',
    tags: ['Best Seller']
  },
  {
    id: '5',
    name: 'Chai Point',
    cuisine: 'Tea, Snacks',
    location: 'Multiple Locations',
    rating: 4.2,
    deliveryTime: '20 mins',
    costForTwo: 300,
    image: 'https://images.unsplash.com/photo-1564890369478-c89ca6d9cda9?w=400&h=300&fit=crop',
    tags: ['Veg']
  },
  {
    id: '6',
    name: 'Truffles',
    cuisine: 'Continental, Italian',
    location: 'Residency Road',
    rating: 4.6,
    deliveryTime: '40 mins',
    costForTwo: 1800,
    image: 'https://images.unsplash.com/photo-1552566626-52f8b828add9?w=400&h=300&fit=crop',
    tags: []
  }
]

export default function TrendingSection() {
  return (
    <section className="py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-7xl mx-auto">
        {/* Section Header */}
        <div className="flex justify-between items-center mb-8">
          <div>
            <h2 className="text-3xl font-bold text-gray-900 mb-2">
              Trending in Namma Ooru
            </h2>
            <p className="text-gray-600">
              Popular spots that locals are loving right now
            </p>
          </div>
          
          <button className="flex items-center space-x-2 text-primary-600 hover:text-primary-700 transition-colors">
            <span className="font-medium">View All</span>
            <ArrowRight className="h-5 w-5" />
          </button>
        </div>

        {/* Restaurant Cards */}
        <div className="flex space-x-6 overflow-x-auto scrollbar-hide pb-4">
          {trendingRestaurants.map((restaurant) => (
            <div key={restaurant.id} className="flex-none w-72">
              <RestaurantCard restaurant={restaurant} />
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
