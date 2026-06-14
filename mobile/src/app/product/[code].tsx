import { Redirect, Stack, useLocalSearchParams } from 'expo-router';
import { useQuery } from '@tanstack/react-query';
import { Image } from 'expo-image';
import { ActivityIndicator, ScrollView, StyleSheet, View } from 'react-native';

import { getProduct, getStock, type Stock } from '@/api/products';
import { ThemedText } from '@/components/themed-text';
import { ThemedView } from '@/components/themed-view';
import { Spacing } from '@/constants/theme';
import { useAuth } from '@/context/auth-context';
import { useTheme } from '@/hooks/use-theme';

function formatPrice(value: number) {
  return `$${value.toLocaleString('es-UY', { maximumFractionDigits: 2 })}`;
}

const WAREHOUSES: { key: keyof Stock; label: string }[] = [
  { key: 'stockNami', label: 'Nami' },
  { key: 'stockClima', label: 'Clima' },
  { key: 'stockSircal', label: 'Sircal' },
  { key: 'stockLafelor', label: 'Lafelor' },
  { key: 'stockAlodenar', label: 'Alodenar' },
];

function StockRow({ label, value, bold }: { label: string; value: number; bold?: boolean }) {
  const theme = useTheme();
  return (
    <View style={[styles.stockRow, { borderTopColor: theme.backgroundSelected }]}>
      <ThemedText type={bold ? 'smallBold' : 'small'}>{label}</ThemedText>
      <ThemedText type={bold ? 'smallBold' : 'small'}>{value}</ThemedText>
    </View>
  );
}

export default function ProductDetailScreen() {
  const { token } = useAuth();
  const { code } = useLocalSearchParams<{ code: string }>();

  const productQuery = useQuery({
    queryKey: ['product', code],
    queryFn: () => getProduct(code),
    enabled: !!code,
  });
  const stockQuery = useQuery({
    queryKey: ['stock', code],
    queryFn: () => getStock(code),
    enabled: !!code,
  });

  if (!token) return <Redirect href="/login" />;

  const product = productQuery.data;
  const stock = stockQuery.data;

  return (
    <ThemedView style={styles.root}>
      <Stack.Screen options={{ title: product?.code ?? code ?? 'Producto' }} />
      <ScrollView contentContainerStyle={styles.content}>
        {productQuery.isLoading ? (
          <ActivityIndicator style={{ marginTop: Spacing.six }} />
        ) : productQuery.isError || !product ? (
          <ThemedText themeColor="textSecondary" style={styles.center}>
            No se pudo cargar el producto.
          </ThemedText>
        ) : (
          <>
            <Image
              source={{ uri: product.imageUrl }}
              style={styles.image}
              contentFit="contain"
              transition={200}
            />
            <ThemedText type="subtitle">{product.name || product.code}</ThemedText>
            <ThemedText type="small" themeColor="textSecondary">
              {product.code}
            </ThemedText>
            {!!product.description && (
              <ThemedText type="small" style={styles.description}>
                {product.description}
              </ThemedText>
            )}
            <ThemedText type="smallBold">
              Precio de lista: {formatPrice(product.listPrice)}
            </ThemedText>

            {/* Stock card */}
            <ThemedView type="backgroundElement" style={styles.card}>
              <ThemedText type="smallBold" style={styles.cardTitle}>
                Stock por depósito
              </ThemedText>

              {stockQuery.isLoading ? (
                <ActivityIndicator />
              ) : stockQuery.isError || !stock ? (
                <ThemedText type="small" themeColor="textSecondary">
                  No se pudo obtener el stock.
                </ThemedText>
              ) : stock.timeout ? (
                <ThemedText type="small" themeColor="textSecondary">
                  El servicio de stock no respondió. Intentá de nuevo.
                </ThemedText>
              ) : (
                <>
                  {WAREHOUSES.map((w) => (
                    <StockRow key={w.key} label={w.label} value={Number(stock[w.key] ?? 0)} />
                  ))}
                  <StockRow label="Total" value={stock.total} bold />
                  {typeof stock.precioCosto === 'number' && (
                    <ThemedText type="small" themeColor="textSecondary" style={styles.cost}>
                      Costo: {formatPrice(stock.precioCosto)}
                    </ThemedText>
                  )}
                </>
              )}
            </ThemedView>
          </>
        )}
      </ScrollView>
    </ThemedView>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1 },
  content: { padding: Spacing.three, gap: Spacing.two },
  image: {
    width: '100%',
    aspectRatio: 1,
    borderRadius: Spacing.three,
    backgroundColor: '#0001',
    marginBottom: Spacing.two,
  },
  description: { marginVertical: Spacing.one },
  card: {
    borderRadius: Spacing.three,
    padding: Spacing.three,
    marginTop: Spacing.three,
    gap: Spacing.one,
  },
  cardTitle: { marginBottom: Spacing.one },
  stockRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    paddingVertical: Spacing.two,
    borderTopWidth: StyleSheet.hairlineWidth,
  },
  cost: { marginTop: Spacing.two },
  center: { textAlign: 'center', marginTop: Spacing.six },
});
