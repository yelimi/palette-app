import { ScrollView, View, Text, StyleSheet } from 'react-native';
import { useRouter } from 'expo-router';
import AppButton from '../../src/components/AppButton';
import { colors, radius, shadow } from '../../src/theme';

const TODAY_PALETTES = [
  { name: '봄 산책', hexes: ['#F4A79D', '#F7D9C4', '#FAF3DD', '#C8D5B9', '#8FB996'] },
  { name: '차분한 오피스', hexes: ['#2B2B2B', '#5C6B73', '#9DB4C0', '#C2DFE3', '#E0FBFC'] },
  { name: '따뜻한 주말', hexes: ['#9C6644', '#B08968', '#DDB892', '#E6CCB2', '#EDE0D4'] },
];

export default function HomeScreen() {
  const router = useRouter();

  return (
    <ScrollView testID="home-screen" contentContainerStyle={styles.container}>
      <View style={styles.hero}>
        <Text testID="home-title" style={styles.heroTitle}>사진 한 장으로{'\n'}나에게 어울리는 색 찾기</Text>
        <Text style={styles.heroDesc}>사진 속 대표 색을 분석해 함께 입기 좋은 색과 옷을 추천해 드려요.</Text>
        <AppButton testID="home-find-color" title="사진으로 색 찾기" icon="camera-outline" onPress={() => router.push('/upload')} />
      </View>

      <Text style={styles.sectionTitle}>오늘의 컬러 조합</Text>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.paletteRow}>
        {TODAY_PALETTES.map((palette) => (
          <View key={palette.name} testID="home-palette-card" style={styles.paletteCard}>
            <View style={styles.paletteStripes}>
              {palette.hexes.map((hex) => (
                <View key={hex} style={[styles.stripe, { backgroundColor: hex }]} />
              ))}
            </View>
            <Text style={styles.paletteName}>{palette.name}</Text>
          </View>
        ))}
      </ScrollView>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { padding: 20, paddingBottom: 40 },
  hero: { backgroundColor: colors.surface, borderRadius: radius.lg, padding: 24, marginBottom: 32 },
  heroTitle: { fontSize: 26, fontWeight: '800', color: colors.text, lineHeight: 36 },
  heroDesc: { fontSize: 15, color: colors.subtext, lineHeight: 22, marginTop: 12, marginBottom: 24 },
  sectionTitle: { fontSize: 18, fontWeight: '800', color: colors.text, marginBottom: 14 },
  paletteRow: { paddingBottom: 32 },
  paletteCard: { width: 160, marginRight: 12, backgroundColor: colors.background, borderRadius: radius.md, ...shadow },
  paletteStripes: { flexDirection: 'row', height: 96, borderTopLeftRadius: radius.md, borderTopRightRadius: radius.md, overflow: 'hidden' },
  stripe: { flex: 1 },
  paletteName: { fontSize: 14, fontWeight: '700', color: colors.text, padding: 12 },
});
