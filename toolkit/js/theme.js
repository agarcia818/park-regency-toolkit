// ============================================
// PARK REGENCY BRAND CONSTANTS
// Single source of truth for all templates
// ============================================

export const BRAND = {
  colors: {
    forest: '#37432B',
    sage: '#8B907C',
    cream: '#F1EBDF',
    white: '#FFFFFF',
    black: '#000000',
    forestLight: '#4a5c3a',
    forestDark: '#2a331f',
    sageLight: '#a5a99a',
    sageDark: '#6e7363',
    creamDark: '#e4dccb',
  },
  fonts: {
    headline: "'Josefin Sans', sans-serif",
    body: "'Cormorant Garamond', Georgia, serif",
  },
  logos: {
    monogramGreen: 'brand/PR-monogram-green.png',
    monogramWhite: 'brand/PR-monogram-white.png',
    monogramBlack: 'brand/PR-monogram-black.png',
    stackedGreen: 'brand/PR-logo-stacked-green.png',
    stackedWhite: 'brand/PR-logo-stacked-white.png',
    horizontalGreen: 'brand/PR-logo-horizontal-green.png',
  },
  company: {
    name: 'PARK REGENCY',
    tagline: 'Luxury Real Estate',
    website: 'parkregency.com',
  },
};

// Social media platform dimensions
export const PLATFORMS = {
  instagram: { width: 1080, height: 1080, label: 'Instagram', aspect: '1:1' },
  facebook: { width: 1200, height: 630, label: 'Facebook', aspect: '1.91:1' },
  linkedin: { width: 1200, height: 627, label: 'LinkedIn', aspect: '1.91:1' },
  story: { width: 1080, height: 1920, label: 'Stories', aspect: '9:16' },
};

// Business card dimensions (in pixels at 300dpi)
export const CARD = {
  width: 1050,  // 3.5" x 300
  height: 600,  // 2" x 300
};

// Cover image dimensions
export const COVERS = {
  facebook: { width: 820, height: 312, label: 'Facebook Cover' },
  linkedin: { width: 1584, height: 396, label: 'LinkedIn Banner' },
};
