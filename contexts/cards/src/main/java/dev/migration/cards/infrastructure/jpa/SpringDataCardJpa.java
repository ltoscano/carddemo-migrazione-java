package dev.migration.cards.infrastructure.jpa;

import java.util.List;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

public interface SpringDataCardJpa extends JpaRepository<CardEntity, String> {
    List<CardEntity> findByCardAcctId(long cardAcctId);
    @Query("select c from CardEntity c where c.cardNum >= :k order by c.cardNum asc")
    List<CardEntity> forward(String k, Pageable p);
    @Query("select c from CardEntity c where c.cardNum < :k order by c.cardNum desc")
    List<CardEntity> backward(String k, Pageable p);
    List<CardEntity> findAllByOrderByCardNumAsc();
}
