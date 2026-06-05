// Site-wide constants. Update SITE_URL when you point your domain at this server.
export const SITE_URL = 'https://ai-consulting.example.com'; // TODO: replace with real domain
export const SITE_TITLE = 'AI Consulting for Small Business';
export const SITE_DESCRIPTION =
  'AI consultant services for small business owners — automation, AI employees, and done-for-you AI implementation. $50K/year guaranteed in payroll savings.';
export const SITE_AUTHOR = 'AI Consulting Team';
export const SITE_LOCALE = 'en_US';
export const TWITTER_HANDLE = '@yourhandle'; // TODO: replace

// Default OG image (replace with branded image when ready)
export const DEFAULT_OG_IMAGE = '/og-default.png';

// Organization schema — surfaces in knowledge panels and rich results
export const ORGANIZATION = {
  '@type': 'ProfessionalService',
  name: SITE_TITLE,
  description: SITE_DESCRIPTION,
  url: SITE_URL,
  areaServed: 'United States',
  serviceType: 'AI Consulting',
  priceRange: '$$$',
};
