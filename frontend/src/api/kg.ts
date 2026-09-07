import client from './client';

export interface GraphNode {
  id: number;
  name: string;
  category: string;
}

export interface GraphLink {
  source_id: number;
  target_id: number;
  relation_type: string;
}

export interface GraphData {
  nodes: GraphNode[];
  links: GraphLink[];
}

export async function getGraph(): Promise<GraphData> {
  const res = await client.get('/kg/graph');
  return res.data;
}
