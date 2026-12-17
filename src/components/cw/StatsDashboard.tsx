import React, { useEffect, useState } from 'react';

// Define the full set of expected keys to avoid runtime errors if data is missing
interface StatsReport {
  summary: {
    total_records: number;
    mean_dist: number;
    mean_v_rel: number;
  };
  outliers: {
    count: number;
  };
  yearly: Record<string, number>;
}

export const StatsDashboard = () => {
  const [data, setData] = useState<StatsReport | null>(null);

  useEffect(() => {
    fetch('/data/report.json')
      .then((res) => res.json())
      .then((json) => setData(json));
  }, []);

  if (!data) return <div>Loading...</div>;

  return (
    <div className="grid grid-cols-3 gap-4">
      <div className="p-4 border rounded">
        <h3>Total Records</h3>
        <p>{data.summary.total_records}</p>
      </div>
      <div className="p-4 border rounded">
        <h3>Mean Distance</h3>
        <p>{data.summary.mean_dist.toFixed(4)} AU</p>
      </div>
      <div className="p-4 border rounded">
        <h3>Mean Velocity</h3>
        <p>{data.summary.mean_v_rel.toFixed(2)} km/s</p>
      </div>
    </div>
  );
};
