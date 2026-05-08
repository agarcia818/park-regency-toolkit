// ============================================
// SOCIAL MEDIA POST TEMPLATES
// 10 posts for agent onboarding packages
// ============================================

import { BRAND } from './theme.js';

// Helper to fill agent data into template strings
export function fillTemplate(template, agent) {
  return template
    .replace(/\{name\}/g, agent.name || 'Agent Name')
    .replace(/\{firstName\}/g, (agent.name || 'Agent').split(' ')[0])
    .replace(/\{title\}/g, agent.title || 'Real Estate Specialist')
    .replace(/\{specialties\}/g, agent.specialties || 'Luxury Real Estate')
    .replace(/\{areas\}/g, agent.areas || 'Your Local Market')
    .replace(/\{phone\}/g, agent.phone || '(000) 000-0000')
    .replace(/\{email\}/g, agent.email || 'agent@parkregency.com')
    .replace(/\{bio\}/g, agent.bio || '');
}

export const POST_TEMPLATES = [
  // ---- POST 1: WELCOME TO THE TEAM ----
  {
    id: 'welcome',
    number: 1,
    title: 'Welcome to the Team',
    category: 'onboarding',
    voice: 'company',
    design: {
      bg: BRAND.colors.cream,
      textColor: BRAND.colors.forest,
      accentColor: BRAND.colors.sage,
      layout: 'welcome',
      showHeadshot: true,
      showLogo: true,
    },
    caption: `We are thrilled to welcome {name} to the Park Regency family as our newest {title}. With deep expertise in {specialties}, {firstName} brings a wealth of knowledge and a commitment to exceptional service that perfectly embodies the Park Regency standard.\n\nPlease join us in welcoming {firstName} to the team. We look forward to the remarkable journey ahead.\n\nConnect with {firstName} today:\n{phone} | {email}`,
    hashtags: '#ParkRegency #NewAgent #WelcomeToTheTeam #LuxuryRealEstate #RealEstateTeam #NewBeginnings #RealEstateAgent #LuxuryHomes #DreamTeam #RealEstateProfessional #JoinTheTeam #LuxuryLiving #PropertyExperts #RealEstateLife #EliteRealEstate',
    tip: 'Post on a Tuesday or Wednesday between 10-11am for maximum engagement. Tag the agent\'s personal account to boost reach.',
  },

  // ---- POST 2: AGENT INTRODUCTION ----
  {
    id: 'introduction',
    number: 2,
    title: 'Agent Introduction',
    category: 'onboarding',
    voice: 'agent',
    design: {
      bg: BRAND.colors.forest,
      textColor: BRAND.colors.cream,
      accentColor: BRAND.colors.sage,
      layout: 'introduction',
      showHeadshot: true,
      showLogo: true,
    },
    caption: `I am incredibly excited to announce that I have joined Park Regency as a {title}. This is a milestone moment in my career, and I could not be more honored to be part of a brokerage that stands for excellence, integrity, and unparalleled service.\n\nSpecializing in {specialties} across {areas}, I am ready to bring my passion and expertise to help you find your perfect property or achieve the best value for your home.\n\nLet us connect. Your real estate journey starts here.\n{phone} | {email}`,
    hashtags: '#ExcitedToAnnounce #ParkRegency #RealEstateAgent #NewChapter #{firstName}RealEstate #LuxuryRealEstate #HomeBuying #HomeSelling #RealEstateExpert #PropertySpecialist #DreamHome #RealEstateGoals #LuxuryListings #TopAgent #RealEstateLife',
    tip: 'This is the agent\'s first post from their account. Ensure their profile bio is updated with Park Regency branding before posting.',
  },

  // ---- POST 3: WHY I CHOSE PARK REGENCY ----
  {
    id: 'why-pr',
    number: 3,
    title: 'Why I Chose Park Regency',
    category: 'onboarding',
    voice: 'agent',
    design: {
      bg: BRAND.colors.forest,
      textColor: BRAND.colors.cream,
      accentColor: BRAND.colors.sage,
      layout: 'quote',
      showHeadshot: false,
      showLogo: true,
    },
    caption: `People ask me why I chose Park Regency, and the answer is simple: excellence is not just a word here, it is a standard.\n\nFrom the moment I walked through the doors, I knew this was where I belonged. A brokerage that values quality over quantity, that prioritizes relationships over transactions, and that empowers its agents to deliver truly extraordinary results.\n\nI am proud to represent Park Regency and everything it stands for.\n\n{phone} | {email}`,
    hashtags: '#ParkRegency #WhyParkRegency #RealEstateExcellence #LuxuryBrokerage #AgentLife #RealEstateCareer #LuxuryRealEstate #PremiumService #RealEstateValues #BrokerageLife #EliteAgent #RealEstateJourney #Professionalism #QualityService #RealEstateStandards',
    tip: 'Encourage the agent to personalize this caption with their own authentic story. Personal narratives get 2-3x more engagement than generic posts.',
  },

  // ---- POST 4: MY EXPERTISE ----
  {
    id: 'expertise',
    number: 4,
    title: 'My Expertise',
    category: 'onboarding',
    voice: 'agent',
    design: {
      bg: BRAND.colors.cream,
      textColor: BRAND.colors.forest,
      accentColor: BRAND.colors.sage,
      layout: 'expertise',
      showHeadshot: true,
      showLogo: true,
    },
    caption: `Real estate is more than buying and selling properties. It is about understanding your vision, your lifestyle, and your future.\n\nAs a {title} with Park Regency, I specialize in:\n\n{specialties}\n\nServing: {areas}\n\nWhether you are searching for your dream home, looking to invest, or ready to make your next move, I am here to guide you every step of the way.\n\nLet us start a conversation.\n{phone} | {email}`,
    hashtags: '#RealEstateExpert #{firstName}RealEstate #ParkRegency #LuxurySpecialist #HomeBuying #HomeSelling #RealEstateInvesting #PropertyExpert #{areas} #LuxuryHomes #DreamHome #RealEstateServices #PersonalizedService #TopProducer #RealEstateGoals',
    tip: 'Great time to use Instagram carousel format: slide 1 = this graphic, slides 2-4 = photos of properties in their specialty areas.',
  },

  // ---- POST 5: MARKET AREA SPOTLIGHT ----
  {
    id: 'area-spotlight',
    number: 5,
    title: 'Market Area Spotlight',
    category: 'onboarding',
    voice: 'agent',
    design: {
      bg: BRAND.colors.sage,
      textColor: BRAND.colors.white,
      accentColor: BRAND.colors.cream,
      layout: 'area-spotlight',
      showHeadshot: false,
      showLogo: true,
    },
    caption: `There is a reason {areas} continues to be one of the most sought-after markets, and I am proud to call it my specialty.\n\nFrom the tree-lined streets to the world-class amenities, this community offers a lifestyle that is truly unmatched. As your local Park Regency expert, I have the insight and connections to help you find the perfect place to call home.\n\nCurious about the market? Let us talk.\n{phone} | {email}`,
    hashtags: '#{areas} #LocalExpert #ParkRegency #LuxuryLiving #RealEstateMarket #CommunitySpotlight #NeighborhoodGuide #HomeBuyers #LuxuryLifestyle #RealEstateInsights #MarketUpdate #DreamNeighborhood #PropertySearch #LocalRealEstate #CommunityLiving',
    tip: 'Replace the placeholder with a stunning local area photo. Golden hour shots of the neighborhood perform best. Add location tag for local discoverability.',
  },

  // ---- POST 6: JUST LISTED ----
  {
    id: 'just-listed',
    number: 6,
    title: 'Just Listed',
    category: 'template',
    voice: 'agent',
    design: {
      bg: BRAND.colors.forest,
      textColor: BRAND.colors.cream,
      accentColor: BRAND.colors.sage,
      layout: 'just-listed',
      showHeadshot: false,
      showLogo: true,
    },
    caption: `Just Listed | [Address]\n\n[Beds] Bed | [Baths] Bath | [SqFt] Sq Ft\nOffered at $[Price]\n\n[2-3 sentences describing the property highlights, unique features, and lifestyle appeal.]\n\nSchedule your private showing today.\n{phone} | {email}\n\n{name} | {title}\nPark Regency`,
    hashtags: '#JustListed #ParkRegency #LuxuryListing #NewListing #ForSale #LuxuryHome #DreamHome #RealEstate #PropertyForSale #HomeTour #LuxuryLiving #OpenHouse #HomeDesign #RealEstateAgent #LuxuryProperty',
    tip: 'Use the best exterior or hero interior photo. Post within 24 hours of MLS listing going live. Add the property address as your location tag.',
  },

  // ---- POST 7: OPEN HOUSE ----
  {
    id: 'open-house',
    number: 7,
    title: 'Open House',
    category: 'template',
    voice: 'agent',
    design: {
      bg: BRAND.colors.cream,
      textColor: BRAND.colors.forest,
      accentColor: BRAND.colors.sage,
      layout: 'open-house',
      showHeadshot: false,
      showLogo: true,
    },
    caption: `Open House This Weekend\n\n[Address]\n[Day], [Date] | [Time] - [Time]\n\n[Beds] Bed | [Baths] Bath | [SqFt] Sq Ft\nOffered at $[Price]\n\nCome experience this remarkable [property type] in person. [1-2 sentences about what makes it special.]\n\nSee you there.\n{name} | Park Regency\n{phone}`,
    hashtags: '#OpenHouse #ParkRegency #OpenHouseWeekend #LuxuryOpenHouse #HomeTour #RealEstate #ForSale #ComeVisit #DreamHome #LuxuryLiving #PropertyTour #HouseHunting #WeekendOpenHouse #RealEstateAgent #HomeShowcase',
    tip: 'Post 2-3 days before the open house, then again the morning of. Stories with countdown stickers drive attendance. Add property address as location.',
  },

  // ---- POST 8: SOLD / UNDER CONTRACT ----
  {
    id: 'sold',
    number: 8,
    title: 'Sold',
    category: 'template',
    voice: 'agent',
    design: {
      bg: BRAND.colors.forest,
      textColor: BRAND.colors.cream,
      accentColor: BRAND.colors.sage,
      layout: 'sold',
      showHeadshot: false,
      showLogo: true,
    },
    caption: `SOLD | [Address]\n\nAnother dream home, another satisfied client. It is an honor to help my clients achieve their real estate goals, and this closing is no exception.\n\n[Optional: 1-2 sentences about the journey or client experience.]\n\nThinking about making your next move? Let us make it happen together.\n{phone} | {email}\n\n{name} | {title}\nPark Regency`,
    hashtags: '#Sold #JustSold #ParkRegency #ClosingDay #RealEstateSuccess #DreamHomeAchieved #HappyClients #RealEstateAgent #LuxurySold #ClosedDeal #HomeSold #ClientSuccess #RealEstateWins #TopAgent #LuxuryRealEstate',
    tip: 'Sold posts are your best social proof. If clients consent, tag them and add a brief testimonial. These posts consistently get the highest engagement.',
  },

  // ---- POST 9: CLIENT TESTIMONIAL ----
  {
    id: 'testimonial',
    number: 9,
    title: 'Client Testimonial',
    category: 'template',
    voice: 'client',
    design: {
      bg: BRAND.colors.cream,
      textColor: BRAND.colors.forest,
      accentColor: BRAND.colors.sage,
      layout: 'testimonial',
      showHeadshot: true,
      showLogo: true,
    },
    caption: `Nothing means more than hearing from a happy client.\n\n"[Client testimonial quote - 2-3 sentences about their experience working with you.]"\n\n— [Client Name]\n\nEvery client deserves an exceptional experience. If you are ready to work with someone who truly cares about your goals, let us connect.\n{phone} | {email}\n\n{name} | {title}\nPark Regency`,
    hashtags: '#ClientTestimonial #HappyClients #ParkRegency #FiveStarService #RealEstateReview #ClientLove #Testimonial #RealEstateAgent #TrustedAdvisor #ClientFirst #RealEstateExcellence #HomeOwner #SatisfiedClients #LuxuryService #RealEstateLife',
    tip: 'Ask clients for testimonials at closing while emotions are high. Video testimonials on Reels/Stories outperform static posts by 3x.',
  },

  // ---- POST 10: MARKET UPDATE ----
  {
    id: 'market-update',
    number: 10,
    title: 'Market Update',
    category: 'template',
    voice: 'agent',
    design: {
      bg: BRAND.colors.forest,
      textColor: BRAND.colors.cream,
      accentColor: BRAND.colors.sage,
      layout: 'market-update',
      showHeadshot: false,
      showLogo: true,
    },
    caption: `{areas} Market Update | [Month Year]\n\nMedian Sale Price: $[Price]\nAvg Days on Market: [Days]\nActive Listings: [Number]\nSold This Month: [Number]\n\nThe numbers tell a story, but understanding what they mean for your specific situation requires a conversation. Whether you are buying, selling, or simply staying informed, I am here to provide the clarity you need.\n\nLet us discuss your strategy.\n{phone} | {email}\n\n{name} | Park Regency`,
    hashtags: '#MarketUpdate #RealEstateMarket #ParkRegency #{areas}RealEstate #MarketStats #RealEstateData #HomeBuyers #HomeSellers #MarketTrends #RealEstateInsights #PropertyMarket #LuxuryMarket #RealEstateNews #LocalMarket #HousingMarket',
    tip: 'Post market updates on the 1st or 2nd of each month. Carousel format works great: slide 1 = headline graphic, slides 2-4 = individual stat breakdowns.',
  },
];
