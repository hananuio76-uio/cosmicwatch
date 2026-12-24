import { NextResponse } from "next/server";
import { getDataset } from "@/lib/cw/db";

// Pre-rendered at build time so dashboard fallback fetches receive the full
// dataset without pagination.
export const dynamic = "force-static";

export async function GET() {
  try {
    const data = await getDataset();
    return NextResponse.json(data);
  } catch (err) {
    console.error("Failed to load CosmicWatch dataset:", err);
    return NextResponse.json(
      { error: "Failed to load dataset from SQLite database." },
      { status: 500 }
    );
  }
}
