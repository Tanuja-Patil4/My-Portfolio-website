import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "Tanuja Patil | AI & Data Science | Analytics & AI", description: "Tanuja Patil is an AI and data science professional building decision-ready analytics, automation and product insights.", openGraph: { title: "Tanuja Patil | AI & Data Science | Analytics & AI", description: "Business × Data × AI × Product Thinking", type: "website" } };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) { return <html lang="en"><body>{children}</body></html>; }
