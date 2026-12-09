import { defineCollection, z } from "astro:content";
import { glob } from "astro/loaders";

const photos = defineCollection({
  loader: glob({ pattern: "*.md", base: "./src/content/photos" }),
  schema: ({ image }) =>
    z.object({
      title: z.string(),
      image: image(),
      alt: z.string(),
      project: z.string().default(""),
      tags: z.array(z.string()).default([]),
      featured: z.boolean().default(false),
      order: z.number().default(100),
    }),
});

const reels = defineCollection({
  loader: glob({ pattern: "*.md", base: "./src/content/reels" }),
  schema: ({ image }) =>
    z.object({
      title: z.string(),
      video: z.string().optional(), // /media/reels/x.mp4 uploaded from the CMS
      link: z.string().url().optional().or(z.literal("")), // or a YouTube / Instagram link
      poster: image(),
      category: z.string().default("Brand"),
      project: z.string().default(""),
      duration: z.number().optional(),
      credit: z.string().default(""),
      featured: z.boolean().default(false),
      order: z.number().default(100),
    }),
});

const work = defineCollection({
  loader: glob({ pattern: "*.md", base: "./src/content/work" }),
  schema: ({ image }) =>
    z.object({
      title: z.string(),
      client: z.string().default(""),
      location: z.string().default("Ahmedabad"),
      category: z.string(),
      type: z.enum(["client", "sample", "concept", "personal"]).default("client"),
      year: z.number(),
      summary: z.string(),
      cover: image(),
      youtube: z.string().url().optional().or(z.literal("")),
      featured: z.boolean().default(false),
      order: z.number().default(100),
    }),
});

const resources = defineCollection({
  loader: glob({ pattern: "*.md", base: "./src/content/resources" }),
  schema: ({ image }) =>
    z.object({
      title: z.string(),
      kind: z.enum(["LUT", "Preset", "Raw footage", "Guide", "Template"]),
      summary: z.string(),
      cover: image().optional(),
      access: z.enum(["free", "request"]).default("request"),
      link: z.string().url().optional().or(z.literal("")),
      size: z.string().default(""),
      order: z.number().default(100),
    }),
});

export const collections = { photos, reels, work, resources };
