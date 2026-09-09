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

export interface DegreeEntry {
  name: string;
  label: string;
  degree: number;
  centrality: number;
}

export interface GraphStats {
  node_counts: Record<string, number>;
  relation_counts: Record<string, number>;
  total_nodes: number;
  total_links: number;
  top_degree: DegreeEntry[];
}

export interface SimilarFormulaItem {
  name: string;
  similarity: number;
  shared_herbs: string[];
}

export interface SimilarFormulaResponse {
  formula: string;
  top_k: number;
  results: SimilarFormulaItem[];
}

export async function getGraph(): Promise<GraphData> {
  const res = await client.get('/kg/graph');
  return res.data;
}

export async function getGraphStats(): Promise<GraphStats> {
  const res = await client.get('/kg/stats');
  return res.data;
}

export async function getSimilarFormula(
  formulaName: string,
  topK = 5
): Promise<SimilarFormulaResponse> {
  const res = await client.get(
    `/kg/similar-formula/${encodeURIComponent(formulaName)}`,
    { params: { top_k: topK } }
  );
  return res.data;
}
