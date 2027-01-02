import { View } from 'react-native';
import { colors } from '../theme';

// 앱 아이콘과 같은 모양: 파스텔 원 5개를 고리 모양으로 배치
export default function AppIconMark({ size = 120 }) {
  const ringRadius = size * 0.34;
  const dot = size * 0.29;
  return (
    <View style={{ width: size, height: size }}>
      {colors.accents.map((color, i) => {
        const angle = -Math.PI / 2 + (i * 2 * Math.PI) / colors.accents.length;
        return (
          <View
            key={color}
            style={{
              position: 'absolute',
              width: dot,
              height: dot,
              borderRadius: dot / 2,
              backgroundColor: color,
              left: size / 2 + ringRadius * Math.cos(angle) - dot / 2,
              top: size / 2 + ringRadius * Math.sin(angle) - dot / 2,
            }}
          />
        );
      })}
    </View>
  );
}
