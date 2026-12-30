import API from './api';

export interface Equipment {
  id: string;
  title: string;
  price: number;
  description: string;
  category: 'Tractors' | 'Irrigation' | 'Seeds' | 'Fertilizers' | 'Tools' | 'Other';
  condition: 'New' | 'Used - Like New' | 'Used - Good' | 'Used - Fair';
  images: string[];
  location: string;
  postedDate: string;
  seller: {
    name: string;
    rating: number;
  };
}

export const getEquipmentListings = async (): Promise<Equipment[]> => {
  try {
    const response = await API.get('/equipment/');
    return response.data;
  } catch (error) {
    console.error('Error fetching equipment listings:', error);
    return [];
  }
};

export const createEquipmentListing = async (
  equipment: Omit<Equipment, 'id' | 'postedDate' | 'seller'>
): Promise<Equipment> => {
  const response = await API.post('/equipment/', equipment);
  return response.data;
};
