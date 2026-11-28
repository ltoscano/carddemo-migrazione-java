package dev.migration.messaging.infrastructure;

import jakarta.jms.ConnectionFactory;
import org.springframework.boot.autoconfigure.jms.DefaultJmsListenerContainerFactoryConfigurer;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.jms.config.DefaultJmsListenerContainerFactory;
import org.springframework.jms.core.JmsTemplate;
import org.springframework.transaction.PlatformTransactionManager;

/**
 * Distributed transactions. The JTA manager is Narayana (dev.snowdrop:narayana-spring-boot-starter): Spring Boot auto-configures
 * - the JtaTransactionManager (PlatformTransactionManager),
 * - the Artemis ConnectionFactory as XA (ActiveMQXAConnectionFactory) wrapped for enlistment,
 * - the DataSource as XA (spring.datasource.xa.*, PGXADataSource) wrapped for enlistment.
 * Here we only wire the listener container to the JTA transaction manager, so that receive + send + JDBC are a single XA transaction.
 */
@Configuration
public class XaConfig {

    @Bean
    DefaultJmsListenerContainerFactory xaListenerFactory(ConnectionFactory cf, PlatformTransactionManager jtaTm, DefaultJmsListenerContainerFactoryConfigurer configurer,
                                                          @org.springframework.beans.factory.annotation.Value("${messaging.xa.enabled:true}") boolean xa) {
        DefaultJmsListenerContainerFactory f = new DefaultJmsListenerContainerFactory();
        configurer.configure(f, cf);
        f.setTransactionManager(xa ? jtaTm : null);   // messaging.xa.enabled=false: NEGATIVE CONTROL (local JMS session only, DB not coordinated)
        f.setSessionTransacted(true);
        return f;
    }

    @Bean
    JmsTemplate jmsTemplate(ConnectionFactory cf) {
        JmsTemplate t = new JmsTemplate(cf);
        t.setSessionTransacted(true);     // participates in the JTA transaction in progress (XA)
        return t;
    }
}
