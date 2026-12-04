import { defineCollection } from 'astro:content';
import { z } from 'astro/zod';
import { docsLoader } from '@astrojs/starlight/loaders';
import { docsSchema } from '@astrojs/starlight/schema';
import { youtubeId } from './youtube';

export const collections = {
	docs: defineCollection({ loader: docsLoader(), schema: docsSchema({
			extend: z.object({
				// The page's YouTube walkthrough, shown after the intro.
				video: z.string().refine(youtubeId, 'video must be a YouTube link').optional(),
			}),
		}),
	}),
};
