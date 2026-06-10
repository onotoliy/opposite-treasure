package com.github.onotoliy.opposite.treasure;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configurers.AbstractHttpConfigurer;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationConverter;
import org.springframework.security.web.SecurityFilterChain;

import java.util.Collection;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.stream.Collectors;

/**
 * Класс описывающий настройку авторизации и аутентификации.
 *
 * @author Anatoliy Pokhresnyi
 */
@Configuration
public class TreasureSecurityConfig {

    private static final Logger LOGGER = LoggerFactory.getLogger(TreasureSecurityConfig.class);

    /**
     * Список ролей которые дают права на чтение.
     */
    private final List<String> reading;

    /**
     * Список ролей которые дают права на модификацию.
     */
    private final List<String> modification;

    /**
     * Консткуртор.
     *
     * @param reading Список ролей которые дают права на чтение.
     * @param modification Список ролей которые дают права на модификацию.
     */
    @Autowired
    public TreasureSecurityConfig(
            @Value("${treasure.roles.modification}") final List<String> modification,
            @Value("${treasure.roles.reading}") final List<String> reading
    ) {
        this.reading = reading;
        this.modification = modification;
    }

    /**
     * Конфигурирует цепочку безопасности Spring Security.
     *
     * @param http Объект конфигурации {@link HttpSecurity}
     * @return Сконфигурированный {@link SecurityFilterChain}
     */
    @Bean
    public SecurityFilterChain securityFilterChain(final HttpSecurity http) {
        return http
                .csrf(AbstractHttpConfigurer::disable)
                .authorizeHttpRequests(auth -> auth
                        .requestMatchers(HttpMethod.POST).hasAnyRole(modification.toArray(new String[0]))
                        .requestMatchers(HttpMethod.PUT).hasAnyRole(modification.toArray(new String[0]))
                        .requestMatchers(HttpMethod.DELETE).hasAnyRole(modification.toArray(new String[0]))
                        .requestMatchers(HttpMethod.GET).hasAnyRole(reading.toArray(new String[0]))
                        .anyRequest()
                        .authenticated()
                )
                .oauth2ResourceServer(oauth2 ->
                        oauth2.jwt(jwt -> jwt.jwtAuthenticationConverter(jwtAuthenticationConverter()))
                )

                .build();
    }

    @Bean
    public JwtAuthenticationConverter jwtAuthenticationConverter() {
        JwtAuthenticationConverter converter = new JwtAuthenticationConverter();
        converter.setJwtGrantedAuthoritiesConverter(jwt -> {
            List<GrantedAuthority> authorities = Optional.ofNullable(jwt.getClaims())
                    .map(ra -> ra.get("realm_access"))
                    .map(ra -> (Map<String, Object>) ra)
                    .map(ra -> ra.get("roles"))
                    .map(roles -> (List<String>) roles)
                    .orElse(Collections.emptyList())
                    .stream()
                    .map(role -> new SimpleGrantedAuthority("ROLE_" + role))
                    .collect(Collectors.toList());

            LOGGER.info(jwt.toString());
            LOGGER.info(authorities.stream().map(GrantedAuthority::getAuthority).collect(Collectors.joining()));

            return authorities;

        });
        return converter;
    }

}
