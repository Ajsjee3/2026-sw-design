package com.easytrade.holding;

import com.easytrade.user.User;
import org.junit.jupiter.api.Test;
import java.math.BigDecimal;
import static org.junit.jupiter.api.Assertions.assertEquals;

class HoldingTest {
    @Test void weightedAverageAndPartialSellKeepCostBasis() {
        User user = new User("QA", "qa@example.invalid", "not-used", "QA", BigDecimal.ZERO);
        Holding holding = new Holding(user, "005930", "삼성전자", 0, BigDecimal.ZERO);
        holding.buy(2, new BigDecimal("70000"));
        holding.buy(1, new BigDecimal("73000"));
        assertEquals(3, holding.getQuantity());
        assertEquals(new BigDecimal("71000.00"), holding.getAveragePrice());
        holding.sell(1);
        assertEquals(2, holding.getQuantity());
        assertEquals(new BigDecimal("71000.00"), holding.getAveragePrice());
    }
}
