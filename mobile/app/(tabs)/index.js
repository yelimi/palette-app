import { useRef, useState } from 'react';
import { ScrollView, View, Text, Pressable, StyleSheet, useWindowDimensions } from 'react-native';
import { useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import AppButton from '../../src/components/AppButton';
import { colors, radius, shadow } from '../../src/theme';

const SCREEN_PADDING = 20;
const CARD_GAP = 14;

const TODAY_PALETTES = [
  { name: '봄 산책', hexes: ['#F4A79D', '#F7D9C4', '#FAF3DD', '#C8D5B9', '#8FB996'] },
  { name: '차분한 오피스', hexes: ['#2B2B2B', '#5C6B73', '#9DB4C0', '#C2DFE3', '#E0FBFC'] },
  { name: '따뜻한 주말', hexes: ['#9C6644', '#B08968', '#DDB892', '#E6CCB2', '#EDE0D4'] },
];

export default function HomeScreen() {
  const router = useRouter();
  const { width } = useWindowDimensions();
  // 컬러 카드는 한 번에 하나씩, 화면 좌우 여백을 뺀 너비 전체로 보여 준다
  const cardWidth = width - SCREEN_PADDING * 2;
  const cardStep = cardWidth + CARD_GAP;
  const paletteScroll = useRef(null);
  const [paletteIndex, setPaletteIndex] = useState(0);
  const lastIndex = TODAY_PALETTES.length - 1;

  const goToPalette = (index) => {
    const next = Math.max(0, Math.min(lastIndex, index));
    paletteScroll.current?.scrollTo({ x: next * cardStep, animated: true });
    setPaletteIndex(next);
  };

  // 손으로 넘겼을 때도 화살표 상태가 맞도록 현재 카드 위치를 계산한다 (끝까지 넘기면 마지막 카드)
  const handlePaletteScrollEnd = (e) => {
    const { contentOffset, contentSize, layoutMeasurement } = e.nativeEvent;
    const atEnd = contentOffset.x + layoutMeasurement.width >= contentSize.width - 1;
    setPaletteIndex(atEnd ? lastIndex : Math.round(contentOffset.x / cardStep));
  };

  return (
    <ScrollView testID="home-screen" contentContainerStyle={styles.container}>
      <View style={styles.hero}>
        <Text testID="home-title" style={styles.heroTitle}>사진 한 장으로{'\n'}나에게 어울리는 색 찾기</Text>
        <Text style={styles.heroDesc}>사진 속 대표 색을 분석해{'\n'}함께 입기 좋은 색과 옷을 추천해 드려요.</Text>
        <AppButton testID="home-find-color" title="사진으로 색 찾기" icon="camera-outline" onPress={() => router.push('/upload')} />
      </View>

      <View style={styles.sectionHeader}>
        <Text style={styles.sectionTitle}>오늘의 컬러 조합</Text>
        <View style={styles.arrows}>
          <Pressable
            testID="home-palette-prev"
            onPress={() => goToPalette(paletteIndex - 1)}
            disabled={paletteIndex === 0}
            style={[styles.arrow, paletteIndex === 0 && styles.arrowDisabled]}
            hitSlop={8}
          >
            <Ionicons name="chevron-back" size={20} color={colors.text} />
          </Pressable>
          <Pressable
            testID="home-palette-next"
            onPress={() => goToPalette(paletteIndex + 1)}
            disabled={paletteIndex === lastIndex}
            style={[styles.arrow, paletteIndex === lastIndex && styles.arrowDisabled]}
            hitSlop={8}
          >
            <Ionicons name="chevron-forward" size={20} color={colors.text} />
          </Pressable>
        </View>
      </View>
      <ScrollView
        ref={paletteScroll}
        horizontal
        showsHorizontalScrollIndicator={false}
        snapToInterval={cardStep}
        decelerationRate="fast"
        onMomentumScrollEnd={handlePaletteScrollEnd}
        contentContainerStyle={styles.paletteRow}
      >
        {TODAY_PALETTES.map((palette) => (
          <View key={palette.name} testID="home-palette-card" style={[styles.paletteCard, { width: cardWidth }]}>
            <View style={[styles.paletteStripes, { height: Math.round(cardWidth * 0.5) }]}>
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
  container: { padding: SCREEN_PADDING, paddingBottom: 40 },
  hero: { backgroundColor: colors.surface, borderRadius: radius.lg, paddingHorizontal: 24, paddingVertical: 36, marginBottom: 40 },
  heroTitle: { fontSize: 28, fontWeight: '800', color: colors.text, lineHeight: 40 },
  heroDesc: { fontSize: 16, color: colors.subtext, lineHeight: 24, marginTop: 16, marginBottom: 32 },
  sectionHeader: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginBottom: 16 },
  sectionTitle: { fontSize: 20, fontWeight: '800', color: colors.text },
  arrows: { flexDirection: 'row' },
  arrow: {
    width: 36,
    height: 36,
    borderRadius: 18,
    borderWidth: 1,
    borderColor: colors.border,
    alignItems: 'center',
    justifyContent: 'center',
    marginLeft: 8,
  },
  arrowDisabled: { opacity: 0.3 },
  paletteRow: { paddingBottom: 32 },
  paletteCard: { marginRight: CARD_GAP, backgroundColor: colors.background, borderRadius: radius.md, ...shadow },
  paletteStripes: { flexDirection: 'row', borderTopLeftRadius: radius.md, borderTopRightRadius: radius.md, overflow: 'hidden' },
  stripe: { flex: 1 },
  paletteName: { fontSize: 16, fontWeight: '700', color: colors.text, padding: 16 },
});
