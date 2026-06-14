import { useState } from 'react';
import { Redirect, useRouter } from 'expo-router';
import { useQuery } from '@tanstack/react-query';
import { Image } from 'expo-image';
import {
  ActivityIndicator,
  FlatList,
  Pressable,
  StyleSheet,
  TextInput,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { searchProducts, type Product } from '@/api/products';
import { ThemedText } from '@/components/themed-text';
import { ThemedView } from '@/components/themed-view';
import { Spacing } from '@/constants/theme';
import { useAuth } from '@/context/auth-context';
import { useDebounce } from '@/hooks/use-debounce';
import { useTheme } from '@/hooks/use-theme';

function formatPrice(value: number) {
  return `$${value.toLocaleString('es-UY', { maximumFractionDigits: 2 })}`;
}

export default function SearchScreen() {
  const { token, user, signOut } = useAuth();
  const theme = useTheme();
  const router = useRouter();

  const [query, setQuery] = useState('');
  const debounced = useDebounce(query.trim(), 350);

  const { data, isFetching, isError } = useQuery({
    queryKey: ['search', debounced],
    queryFn: () => searchProducts(debounced),
    enabled: debounced.length >= 2,
  });

  if (!token) return <Redirect href="/login" />;

  function renderItem({ item }: { item: Product }) {
    return (
      <Pressable
        onPress={() => router.push(`/product/${encodeURIComponent(item.code)}`)}
        style={({ pressed }) => [pressed && styles.pressed]}>
        <ThemedView type="backgroundElement" style={styles.row}>
          <Image
            source={{ uri: item.imageUrl }}
            style={styles.thumb}
            contentFit="contain"
            transition={150}
          />
          <View style={styles.rowText}>
            <ThemedText type="smallBold" numberOfLines={2}>
              {item.name || item.code}
            </ThemedText>
            <ThemedText type="small" themeColor="textSecondary">
              {item.code}
            </ThemedText>
            <ThemedText type="small">{formatPrice(item.listPrice)}</ThemedText>
          </View>
        </ThemedView>
      </Pressable>
    );
  }

  return (
    <ThemedView style={styles.root}>
      <SafeAreaView style={styles.safe} edges={['top', 'left', 'right']}>
        <View style={styles.header}>
          <View style={{ flex: 1 }}>
            <ThemedText type="subtitle">Stock</ThemedText>
            {user?.name && (
              <ThemedText type="small" themeColor="textSecondary">
                {user.name}
              </ThemedText>
            )}
          </View>
          <Pressable onPress={() => void signOut()} hitSlop={8}>
            <ThemedText type="linkPrimary">Salir</ThemedText>
          </Pressable>
        </View>

        <TextInput
          value={query}
          onChangeText={setQuery}
          placeholder="Buscar por código, nombre o descripción"
          placeholderTextColor={theme.textSecondary}
          autoCapitalize="none"
          autoCorrect={false}
          style={[styles.input, { backgroundColor: theme.backgroundElement, color: theme.text }]}
        />

        <FlatList
          data={data ?? []}
          keyExtractor={(item) => item.code}
          renderItem={renderItem}
          contentContainerStyle={styles.list}
          keyboardShouldPersistTaps="handled"
          ListEmptyComponent={
            <View style={styles.empty}>
              {isFetching ? (
                <ActivityIndicator />
              ) : isError ? (
                <ThemedText themeColor="textSecondary" style={styles.centerText}>
                  No se pudo conectar con el servidor.
                </ThemedText>
              ) : debounced.length < 2 ? (
                <ThemedText themeColor="textSecondary" style={styles.centerText}>
                  Escribí al menos 2 caracteres para buscar.
                </ThemedText>
              ) : (
                <ThemedText themeColor="textSecondary" style={styles.centerText}>
                  Sin resultados para “{debounced}”.
                </ThemedText>
              )}
            </View>
          }
        />
      </SafeAreaView>
    </ThemedView>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1 },
  safe: { flex: 1, paddingHorizontal: Spacing.three },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: Spacing.two,
  },
  input: {
    borderRadius: Spacing.three,
    paddingHorizontal: Spacing.three,
    paddingVertical: Spacing.two,
    fontSize: 16,
    marginBottom: Spacing.two,
  },
  list: { gap: Spacing.two, paddingBottom: Spacing.six },
  row: {
    flexDirection: 'row',
    gap: Spacing.three,
    padding: Spacing.two,
    borderRadius: Spacing.three,
    alignItems: 'center',
  },
  rowText: { flex: 1, gap: 2 },
  thumb: { width: 64, height: 64, borderRadius: Spacing.two, backgroundColor: '#0001' },
  pressed: { opacity: 0.7 },
  empty: { paddingTop: Spacing.six, alignItems: 'center' },
  centerText: { textAlign: 'center' },
});
