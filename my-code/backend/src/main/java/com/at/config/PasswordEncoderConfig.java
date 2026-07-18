package com.at.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;

/**
 * Central password-hash configuration.
 *
 * <p>数据库现有 seed 账号密码均为 BCrypt 哈希（$2a$/$2b$ 前缀，无 {bcrypt} id 前缀）。
 * 直接使用 BCryptPasswordEncoder 而非 DelegatingPasswordEncoder，
 * 避免无 id 前缀的哈希在 matches() 时抛 "no PasswordEncoder mapped for id null"。
 * BCryptPasswordEncoder 兼容 $2a$ / $2b$ / $2y$ 三种 BCrypt 变体。
 */
@Configuration
public class PasswordEncoderConfig {

    @Bean
    public PasswordEncoder passwordEncoder() {
        return new BCryptPasswordEncoder();
    }
}


