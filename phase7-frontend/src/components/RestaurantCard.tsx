'use client'

import { Star, Clock, DollarSign } from 'lucide-react'
import Image from 'next/image'

interface RestaurantCardProps {
  restaurant: {
    id: string
    name: string
    cuisine: string
    location: string
    rating: number
    deliveryTime: string
    costForTwo: number
    image: string
    tags?: string[]
  }
}

export default function RestaurantCard({ restaurant }: RestaurantCardProps) {
  return (
    <div className="card hover:shadow-lg transition-shadow duration-300 cursor-pointer">
      {/* Restaurant Image */}
      <div className="relative h-48 overflow-hidden">
        <Image
          src={restaurant.image}
          alt={restaurant.name}
          fill
          className="object-cover"
          sizes="(max-width: 768px) 100vw, (max-width: 1200px) 50vw, 33vw"
        />
        
        {/* Tags */}
        {restaurant.tags && restaurant.tags.length > 0 && (
          <div className="absolute top-2 left-2 flex gap-2">
            {restaurant.tags.map((tag, index) => (
              <span
                key={index}
                className={`px-2 py-1 text-xs font-medium rounded ${
                  tag === 'Veg' 
                    ? 'bg-green-100 text-green-800'
                    : tag === 'Best Seller'
                    ? 'bg-orange-100 text-orange-800'
                    : 'bg-gray-100 text-gray-800'
                }`}
              >
                {tag}
              </span>
            ))}
          </div>
        )}
      </div>

      {/* Restaurant Info */}
      <div className="p-4">
        <h3 className="text-lg font-semibold text-gray-900 mb-1">{restaurant.name}</h3>
        
        <div className="text-sm text-gray-600 mb-2">
          {restaurant.cuisine} • {restaurant.location}
        </div>

        {/* Rating and Delivery Time */}
        <div className="flex items-center justify-between mb-2">
          <div className="flex items-center space-x-1">
            <Star className="h-4 w-4 text-yellow-400 fill-current" />
            <span className="text-sm font-medium text-gray-900">{restaurant.rating}</span>
          </div>
          
          <div className="flex items-center space-x-1 text-sm text-gray-600">
            <Clock className="h-4 w-4" />
            <span>{restaurant.deliveryTime}</span>
          </div>
        </div>

        {/* Cost */}
        <div className="flex items-center space-x-1 text-sm text-gray-600">
          <DollarSign className="h-4 w-4" />
          <span>₹{restaurant.costForTwo} for two</span>
        </div>
      </div>
    </div>
  )
}
