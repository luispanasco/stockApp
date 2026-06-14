import { api } from './client';

export type Product = {
  code: string;
  name: string;
  description: string;
  listPrice: number;
  isPublic: boolean;
  brandId: number | null;
  categoryId: string | null;
  imageUrl: string;
};

export type Stock = {
  count: number;
  stockNami: number;
  stockClima: number;
  stockSircal: number;
  stockLafelor: number;
  stockAlodenar: number;
  total: number;
  descripcion: string;
  precioLista: number;
  precioCosto?: number; // only present for authorized roles
  timeout?: boolean;
};

export async function searchProducts(q: string): Promise<Product[]> {
  const { data } = await api.get<{ results: Product[] }>('/products/search', { params: { q } });
  return data.results;
}

export async function getProduct(code: string): Promise<Product> {
  const { data } = await api.get<Product>(`/products/${encodeURIComponent(code)}`);
  return data;
}

export async function getStock(code: string): Promise<Stock> {
  const { data } = await api.get<Stock>(`/products/${encodeURIComponent(code)}/stock`);
  return data;
}
