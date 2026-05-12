'use client'

import Image from 'next/image'

const collections = [
  {
    id: '1',
    title: 'Best Breakfast Spots',
    description: '12 Places to start your morning right',
    image: 'https://images.unsplash.com/photo-1534422298391-e4f5cea5c5f2?w=600&h=400&fit=crop',
    placeCount: 12
  },
  {
    id: '2',
    title: 'Rooftop Fine Dining',
    description: '8 Places with breathtaking views',
    image: 'https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=600&h=400&fit=crop',
    placeCount: 8
  },
  {
    id: '3',
    title: 'Healthy & Vegan Eats',
    description: '15 Spots for guilt-free indulgence',
    image: 'https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=600&h=400&fit=crop',
    placeCount: 15
  },
  {
    id: '4',
    title: 'Late Night Cravings',
    description: '10 Places open past midnight',
    image: 'https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=600&h=400&fit=crop',
    placeCount: 10
  },
  {
    id: '5',
    title: 'Budget-Friendly Buffets',
    description: '6 All-you-can-eat wonders',
    image: 'https://images.unsplash.com/photo-1565299624946-b28f40a0a38a?w=600&h=400&fit=crop',
    placeCount: 6
  },
  {
    id: '6',
    title: 'Coffee & Conversations',
    description: '20 Perfect cafés for work dates',
    image: 'https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=600&h=400&fit=crop',
    placeCount: 20
  }
]

export default function CollectionsSection() {
  return (
    <section className="py-12 px-4 sm:px-6 lg:px-8 bg-gray-50">
      <div className="max-w-7xl mx-auto">
        {/* Section Header */}
        <div className="text-center mb-12">
          <h2 className="text-3xl font-bold text-gray-900 mb-4">
            Top Curated Collections
          </h2>
          <p className="text-gray-600 max-w-2xl mx-auto">
            Carefully selected restaurant collections for every mood and occasion
          </p>
        </div>

        {/* Collections Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {collections.map((collection) => (
            <div
              key={collection.id}
              className="card hover:shadow-lg transition-shadow duration-300 cursor-pointer group"
            >
              {/* Collection Image */}
              <div className="relative h-48 overflow-hidden">
                <Image
                  src={collection.image}
                  alt={collection.title}
                  fill
                  className="object-cover group-hover:scale-105 transition-transform duration-300"
                  sizes="(max-width: 768px) 100vw, (max-width: 1200px) 50vw, 33vw"
                />
                
                {/* Overlay */}
                <div className="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent" />
                
                {/* Content Overlay */}
                <div className="absolute bottom-0 left-0 right-0 p-6 text-white">
                  <h3 className="text-xl font-bold mb-2">{collection.title}</h3>
                  <p className="text-sm text-gray-200 mb-2">{collection.description}</p>
                  <p className="text-xs text-gray-300">{collection.placeCount} Places</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
