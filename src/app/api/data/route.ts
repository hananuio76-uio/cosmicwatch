import { NextResponse } from "next/server";
import { getDataset } from "@/lib/cw/db";

// force-static: the JSON is pre-rendered once at build time and served as a
// static file. No serverless function runs on each request — fast + reliable.
export const dynamic = "force-static";

export async function GET(request: Request) {
  try {
    const { searchParams } = new URL(request.url);
    const page = parseInt(searchParams.get("page") ?? "1", 10);
    const pageSize = parseInt(searchParams.get("pageSize") ?? "100", 10);

    const data = await getDataset();

    const total = data.records.length;
    const start = (page - 1) * pageSize;
    const end = start + pageSize;
    const paginatedRecords = data.records.slice(start, end);

    return NextResponse.json({
      records: paginatedRecords,
      meta: {
        ...data.meta,
        total,
        page,
        pageSize,
        totalPages: Math.ceil(total / pageSize),
        hasMore: end < total,
      },
    });
  } catch (err) {
    console.error("Failed to load CosmicWatch dataset:", err);
    return NextResponse.json(
      { error: "Failed to load dataset from SQLite database." },
      { status: 500 }
    );
  }
}
