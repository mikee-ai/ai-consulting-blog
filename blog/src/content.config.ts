import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const blog = defineCollection({
  loader: glob({ base: './src/content/blog', pattern: '**/*.{md,mdx}' }),
  schema: ({ image }) =>
    z.object({
      title: z.string().max(70, 'Title must be ≤70 chars for SERP display'),
      description: z.string().min(120).max(160, 'Meta description must be 120-160 chars'),
      pubDate: z.coerce.date(),
      updatedDate: z.coerce.date().optional(),
      heroImage: z.optional(image()),
      // SEO targeting
      primaryKeyword: z.string(),
      secondaryKeywords: z.array(z.string()).default([]),
      // Article schema fields
      author: z.string().default('AI Consulting Team'),
      category: z.enum(['ai-consulting', 'ai-tools', 'ai-automation', 'case-studies', 'guides']).default('guides'),
      // Optional FAQ for FAQPage schema
      faqs: z
        .array(z.object({ q: z.string(), a: z.string() }))
        .optional(),
      // Mark draft posts so they don't ship
      draft: z.boolean().default(false),
    }),
});

export const collections = { blog };
