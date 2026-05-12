# Phase 7: Frontend Development - BengaluruEats

## Overview
Phase 7 implements a modern, responsive web application for the restaurant recommendation system. Built with Next.js 14, TypeScript, and Tailwind CSS, this frontend provides an intuitive user interface for discovering the best restaurants in Bengaluru.

## Features
- **Modern UI/UX**: Clean, responsive design matching the provided design mockup
- **Search Functionality**: Advanced search with location, cuisine, budget, and rating filters
- **Restaurant Discovery**: Trending restaurants and curated collections
- **API Integration**: Seamless integration with Phase 5 recommendation API
- **Mobile Responsive**: Optimized for all device sizes
- **Loading States**: Smooth loading indicators and error handling
- **Interactive Components**: Hover effects, transitions, and micro-interactions

## Project Structure
```
phase7-frontend/
├── src/
│   ├── app/
│   │   ├── globals.css          # Global styles and Tailwind configuration
│   │   ├── layout.tsx           # Root layout component
│   │   └── page.tsx             # Home page
│   ├── components/
│   │   ├── Header.tsx           # Navigation header
│   │   ├── HeroSection.tsx      # Hero section with search
│   │   ├── RestaurantCard.tsx   # Individual restaurant card
│   │   ├── TrendingSection.tsx  # Trending restaurants section
│   │   ├── CollectionsSection.tsx # Curated collections
│   │   ├── Footer.tsx           # Footer with links and app download
│   │   └── LoadingSpinner.tsx   # Loading indicator
│   └── lib/
│       └── api.ts               # API integration layer
├── package.json                 # Dependencies and scripts
├── next.config.js              # Next.js configuration
├── tailwind.config.js          # Tailwind CSS configuration
└── README.md                   # This file
```

## Tech Stack

### Frontend Framework
- **Next.js 14**: React framework with App Router
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Utility-first CSS framework
- **Lucide React**: Icon library

### API Integration
- **Axios**: HTTP client for API calls
- **Custom API Layer**: Structured API integration with error handling

### Development Tools
- **ESLint**: Code linting
- **PostCSS**: CSS processing
- **Hot Reload**: Development server with fast refresh

## Setup and Installation

### Prerequisites
- Node.js 18+ 
- npm or yarn package manager
- Phase 5 API running on `http://localhost:8003`

### Installation

1. **Clone/Download the project**:
   ```bash
   cd phase7-frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   # or
   yarn install
   ```

3. **Environment Setup**:
   Create `.env.local` file:
   ```env
   NEXT_PUBLIC_API_URL=http://localhost:8003
   ```

4. **Start Development Server**:
   ```bash
   npm run dev
   # or
   yarn dev
   ```

5. **Open in Browser**:
   Navigate to `http://localhost:3000`

## Components Overview

### Header Component
- Responsive navigation with mobile menu
- Brand logo and navigation links
- Sign-in button and search icon
- Sticky positioning for easy access

### HeroSection Component
- Eye-catching background image with overlay
- Search form with multiple filters:
  - Location (with pin icon)
  - Cuisine (with chef hat icon)
  - Budget (with dollar sign icon)
  - Rating (with star icon)
- Integrated with Phase 5 API for real recommendations

### RestaurantCard Component
- Restaurant image with tags (Veg, Best Seller)
- Restaurant name and location
- Cuisine type and rating
- Delivery time and cost information
- Hover effects and transitions

### TrendingSection Component
- Horizontal scrollable restaurant cards
- "View All" navigation link
- Mock data for popular restaurants
- Responsive grid layout

### CollectionsSection Component
- Grid of curated restaurant collections
- Background images with gradient overlays
- Collection titles and descriptions
- Place count indicators

### Footer Component
- Company information and social links
- Legal and company navigation
- App download buttons (Google Play, App Store)
- Copyright information

## API Integration

### Recommendation API
The frontend integrates with the Phase 5 recommendation API:

```typescript
// Example API call
const recommendations = await recommendationAPI.getRecommendationsByParams(
  'Koramangala',    // location
  'Italian',        // cuisine
  'medium',         // budget
  4.0,              // min rating
  5                 // top_k
);
```

### API Endpoints
- `GET /api/v1/recommendations` - Get recommendations
- `GET /health` - API health check

### Error Handling
- Graceful fallback to mock data
- User-friendly error messages
- Loading states during API calls

## Design System

### Colors
- **Primary**: Orange (#FF6B35) - Brand color
- **Gray Scale**: Various shades for text and backgrounds
- **Success**: Green for positive indicators
- **Warning**: Orange for alerts

### Typography
- **Font Family**: Inter
- **Weights**: 400 (regular), 500 (medium), 600 (semibold), 700 (bold)
- **Sizes**: Responsive scaling across devices

### Components
- **Buttons**: Primary and secondary variants
- **Cards**: Soft shadows and rounded corners
- **Forms**: Consistent input styling
- **Navigation**: Mobile-first approach

## Responsive Design

### Breakpoints
- **Mobile**: < 768px
- **Tablet**: 768px - 1024px
- **Desktop**: > 1024px

### Mobile Features
- Collapsible navigation menu
- Touch-friendly interface elements
- Optimized image sizes
- Readable text sizes

### Desktop Features
- Hover states and transitions
- Larger grid layouts
- Enhanced visual effects
- Keyboard navigation support

## Performance Optimizations

### Image Optimization
- Next.js Image component usage
- Responsive image sizing
- Lazy loading for better performance
- WebP format support

### Code Splitting
- Automatic code splitting by Next.js
- Component-level lazy loading
- Optimized bundle sizes

### Caching
- API response caching
- Static asset optimization
- Browser caching headers

## Development Workflow

### Local Development
1. Start Phase 5 API server (`http://localhost:8003`)
2. Start frontend development server (`http://localhost:3000`)
3. Make changes with hot reload
4. Test responsive design

### Building for Production
```bash
npm run build
npm run start
```

### Code Quality
- TypeScript for type safety
- ESLint for code quality
- Component reusability
- Consistent naming conventions

## Future Enhancements

### Planned Features
- User authentication system
- Restaurant detail pages
- Review and rating system
- Favorites and bookmarks
- Real-time notifications
- Progressive Web App (PWA) features

### Performance Improvements
- Server-side rendering (SSR)
- Static site generation (SSG)
- Advanced caching strategies
- Bundle optimization

### Accessibility
- ARIA labels and roles
- Keyboard navigation
- Screen reader support
- High contrast mode

## Integration with Other Phases

### Phase 5 Integration
- API proxy configuration in Next.js
- Error handling for API failures
- Loading states during API calls
- Data transformation for UI components

### Phase 6 Integration (Future)
- User feedback collection
- Performance monitoring
- Error reporting
- User analytics

## Troubleshooting

### Common Issues

**API Connection Error**:
- Ensure Phase 5 API is running on port 8003
- Check network connectivity
- Verify API endpoint configuration

**Build Errors**:
- Install all dependencies
- Check Node.js version compatibility
- Clear Next.js cache: `rm -rf .next`

**Styling Issues**:
- Verify Tailwind CSS configuration
- Check CSS imports in layout
- Ensure responsive breakpoints are working

### Development Tips
- Use browser DevTools for responsive testing
- Check network tab for API calls
- Monitor console for errors
- Use React DevTools for component debugging

## Deployment

### Production Deployment
1. Build the application: `npm run build`
2. Start production server: `npm run start`
3. Configure environment variables
4. Set up reverse proxy (nginx/Apache)
5. Enable HTTPS

### Environment Variables
```env
NEXT_PUBLIC_API_URL=https://your-api-domain.com
NODE_ENV=production
```

## Support

For issues and questions:
1. Check the troubleshooting section
2. Verify API connectivity
3. Review browser console for errors
4. Ensure all dependencies are installed

---

**Phase 7 Status**: ✅ Complete - Modern, responsive frontend application ready for production deployment and integration with the restaurant recommendation ecosystem.
